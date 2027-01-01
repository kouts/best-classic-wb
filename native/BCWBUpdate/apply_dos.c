#include "apply_dos.h"
#include "ui_text.h"
#include "self_replace.h"
#include "vendor/wjcryptlib/WjCryptLib_Sha256.h"

#include <dos/dos.h>
#include <dos/dosextens.h>
#include <proto/dos.h>

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { DEST_CAP = PATH_CAP + 64 };

struct target {
    LONG type, protection;
    bool present;
    char comment[80];
};

static bool dos_problem(struct problem *error, const char *action, const char *path, LONG code)
{
    if (code == ERROR_OBJECT_IN_USE)
        return problem(error, "%s %s. The file is in use. Close the application using it, then choose Retry.",
                       action, path);
    return problem(error, "%s %s (DOS error %ld).", action, path, (long)code);
}

static bool system_name(char physical[DEST_CAP], struct problem *error)
{
    BPTR lock = Lock("SYS:", ACCESS_READ);
    if (!lock)
        return dos_problem(error, "Could not lock", "SYS:", IoErr());
    bool ok = NameFromLock(lock, physical, DEST_CAP);
    LONG code = IoErr();
    UnLock(lock);
    return ok || dos_problem(error, "Could not resolve", "SYS:", code);
}

static bool inspect(const char *physical, const char *path, struct target *entry, struct problem *error)
{
    memset(entry, 0, sizeof(*entry));
    BPTR lock = Lock((STRPTR)path, ACCESS_READ);
    if (!lock) {
        LONG code = IoErr();
        return code == ERROR_OBJECT_NOT_FOUND || code == ERROR_DIR_NOT_FOUND ||
               dos_problem(error, "Could not inspect", path, code);
    }
    struct FileInfoBlock info __attribute__((aligned(4)));
    char expected[DEST_CAP], actual[DEST_CAP];
    strcpy(expected, physical);
    bool ok = Examine(lock, &info) && NameFromLock(lock, actual, sizeof(actual)) &&
              AddPart(expected, (STRPTR)path + 4, sizeof(expected));
    LONG code = IoErr();
    UnLock(lock);
    if (!ok)
        return dos_problem(error, "Could not resolve", path, code);
    if (path_order(actual, expected))
        return problem(error, "%s resolves outside its intended system path (%s).", path, actual);
    entry->type = info.fib_DirEntryType;
    entry->protection = info.fib_Protection;
    entry->present = true;
    memcpy(entry->comment, info.fib_Comment, sizeof(entry->comment));
    entry->comment[sizeof(entry->comment) - 1] = '\0';
    return true;
}

static bool make_drawer(const char *path, struct problem *error)
{
    BPTR lock = CreateDir((STRPTR)path);
    if (!lock)
        return dos_problem(error, "Could not create", path, IoErr());
    UnLock(lock);
    return true;
}

static bool parents(const char *physical, char *path, bool create, bool *found, struct problem *error)
{
    *found = true;
    for (char *separator = strchr(path, '/'); separator; separator = strchr(separator + 1, '/')) {
        *separator = '\0';
        struct target entry;
        if (!inspect(physical, path, &entry, error))
            return false;
        if (!entry.present) {
            if (!create) {
                *found = false;
                return true;
            }
            if (!make_drawer(path, error) || !inspect(physical, path, &entry, error))
                return false;
        }
        if (entry.type <= 0) {
            if (!create) {
                *found = false;
                return true;
            }
            return problem(error, "Cannot create an installed path under the file %s.", path);
        }
        *separator = '/';
    }
    return true;
}

bool start_update_log(const char *version, bool backup, struct problem *error)
{
    char root[DEST_CAP];
    struct target temp, entry;
    if (!system_name(root, error) || !inspect(root, "SYS:Temp", &temp, error) ||
        !inspect(root, UPDATE_LOG, &entry, error))
        return false;
    if (!temp.present || temp.type <= 0 || (entry.present && entry.type != ST_FILE))
        return problem(error, "The update log requires a regular file in SYS:Temp.");
    BPTR file = Open(UPDATE_LOG, MODE_NEWFILE);
    if (!file)
        return dos_problem(error, "Could not start", UPDATE_LOG, IoErr());
    if (!Close(file))
        return dos_problem(error, "Could not close", UPDATE_LOG, IoErr());
    return update_log(error, "Preparing update from BCWB %s. Backup %s.", version, backup ? "enabled" : "disabled");
}

bool update_log(struct problem *error, const char *format, ...)
{
    char line[2 * PATH_CAP + 128];
    va_list args;
    va_start(args, format);
    int size = vsnprintf(line, sizeof(line) - 1, format, args);
    va_end(args);
    if (size < 0)
        return problem(error, "Could not format the update log entry.");
    if ((size_t)size > sizeof(line) - 2)
        size = sizeof(line) - 2;
    line[size++] = '\n';
    char root[DEST_CAP];
    struct target entry;
    if (!system_name(root, error) || !inspect(root, UPDATE_LOG, &entry, error))
        return false;
    if (!entry.present || entry.type != ST_FILE)
        return problem(error, "The existing update log is unavailable at " UPDATE_LOG ".");
    BPTR file = Open(UPDATE_LOG, MODE_READWRITE);
    if (!file)
        return dos_problem(error, "Could not open", UPDATE_LOG, IoErr());
    bool ok = Seek(file, 0, OFFSET_END) != -1 && Write(file, line, size) == size;
    LONG code = IoErr();
    if (!Close(file) && ok) {
        ok = false;
        code = IoErr();
    }
    return ok || dos_problem(error, "Could not append to", UPDATE_LOG, code);
}

static bool delete_target(const char *path, const struct target *entry, bool retain_nonempty,
                          bool *retained, struct problem *error)
{
    *retained = false;
    if (DeleteFile((STRPTR)path))
        return true;
    LONG code = IoErr();
    if (code == ERROR_DELETE_PROTECTED && (entry->protection & FIBF_DELETE)) {
        if (!SetProtection((STRPTR)path, entry->protection & ~FIBF_DELETE))
            return dos_problem(error, "Could not unlock protection on", path, IoErr());
        if (DeleteFile((STRPTR)path))
            return true;
        code = IoErr();
        if (!SetProtection((STRPTR)path, entry->protection))
            return dos_problem(error, "Could not restore protection on", path, IoErr());
    }
    if (retain_nonempty && code == ERROR_DIRECTORY_NOT_EMPTY) {
        *retained = true;
        return true;
    }
    return dos_problem(error, "Could not remove", path, code);
}

static bool metadata(const char *path, const struct operation *op, struct problem *error)
{
    if (!SetComment((STRPTR)path, (STRPTR)op->comment))
        return dos_problem(error, "Could not set the comment on", path, IoErr());
    if (!SetProtection((STRPTR)path, op->protection))
        return dos_problem(error, "Could not set protection on", path, IoErr());
    return true;
}

static const struct operation *updater_operation(const struct manifest *manifest, size_t *position)
{
    for (size_t i = 0; i < manifest->operation_count; ++i) {
        const struct operation *op = &manifest->operations[i];
        if (op->action != REMOVE_FILE && !op->directory && !path_order(op->path, UPDATER_REL)) {
            *position = i;
            return op;
        }
    }
    return NULL;
}

static bool program_path(const char *physical, const char *path, struct target *entry, struct problem *error)
{
    return inspect(physical, path, entry, error) &&
           (!entry->present || entry->type == ST_FILE || problem(error, "%s is not a regular file.", path));
}

static bool same_program(const struct identity *left, const struct identity *right)
{
    return left->size == right->size && !memcmp(left->digest, right->digest, sizeof(left->digest));
}

/* The released updater is an Amiga Hunk. Hash every byte, including its header. */
static bool program_identity(const char *path, BPTR copy, struct identity *identity,
                             const struct offline_progress *progress, struct problem *error)
{
    BPTR file = Open((STRPTR)path, MODE_OLDFILE);
    if (!file)
        return dos_problem(error, "Could not read the updater executable", path, IoErr());
    unsigned char *buffer = malloc(16 * 1024);
    if (!buffer) {
        Close(file);
        return problem(error, "Out of memory checking %s.", path);
    }
    const unsigned char header[] = {0, 0, 3, 0xf3};
    Sha256Context sha;
    Sha256Initialise(&sha);
    identity->size = 0;
    bool ok = true;
    for (;;) {
        LONG got = Read(file, buffer, 16 * 1024);
        if (got < 0) {
            ok = dos_problem(error, "Could not read the updater executable", path, IoErr());
            break;
        }
        if (!identity->size && (got < (LONG)sizeof(header) || memcmp(buffer, header, sizeof(header)))) {
            ok = problem(error, "%s does not have an Amiga Hunk executable header.", path);
            break;
        }
        if (!got)
            break;
        if ((uint32_t)got > MEMBER_LIMIT - identity->size) {
            ok = problem(error, "Updater executable exceeds the supported file size: %s.", path);
            break;
        }
        Sha256Update(&sha, buffer, (uint32_t)got);
        identity->size += (uint32_t)got;
        if (copy && Write(copy, buffer, got) != got) {
            ok = dos_problem(error, "Could not write the emergency updater copy", UPDATER_COPY, IoErr());
            break;
        }
        if (progress && progress->cancelled)
            progress->cancelled(progress->context);
    }
    SHA256_HASH hash;
    Sha256Finalise(&sha, &hash);
    memcpy(identity->digest, hash.bytes, sizeof(identity->digest));
    free(buffer);
    Close(file);
    return ok;
}

struct self_update {
    const char *physical;
    const struct operation *operation;
    const struct offline_progress *progress;
    char destination[DEST_CAP], ready[PATH_CAP];
    struct target live, saved, displaced;
    struct identity original;
};

static bool describe_promotion(struct self_update *self, struct promotion *state, struct problem *error)
{
    struct target parent;
    if (!inspect(self->physical, "SYS:System", &parent, error))
        return false;
    if (!parent.present || parent.type <= 0)
        return problem(error, "SYS:System must be a drawer on the system disk.");
    if (!program_path(self->physical, self->destination, &self->live, error) ||
        !program_path(self->physical, UPDATER_FALLBACK, &self->saved, error) ||
        !program_path(self->physical, UPDATER_DISPLACED, &self->displaced, error))
        return false;
    struct identity live, displaced;
    if (self->live.present && !program_identity(self->destination, 0, &live, self->progress, error))
        return false;
    if (self->saved.present) {
        if (!program_identity(UPDATER_FALLBACK, 0, &self->original, self->progress, error))
            return false;
        if (self->displaced.present) {
            if (!program_identity(UPDATER_DISPLACED, 0, &displaced, self->progress, error))
                return false;
            if (!same_program(&displaced, &self->original))
                return problem(error, "The saved and displaced BCWBUpdate files differ. See " RECOVERY_HELP ".");
        }
    } else if (self->live.present) {
        self->original = live;
    }
    state->saved = self->saved.present;
    state->displaced = self->displaced.present;
    state->live = classify_updater(self->live.present, state->saved, state->displaced,
        self->live.present && state->saved && same_program(&live, &self->original),
        self->live.present && same_program(&live, &self->operation->file));
    return true;
}

static bool save_updater(void *context, struct problem *error)
{
    struct self_update *self = context;
    struct target staged;
    bool retained;
    if (!program_path(self->physical, UPDATER_COPY, &staged, error) ||
        (staged.present && !delete_target(UPDATER_COPY, &staged, false, &retained, error)))
        return false;
    BPTR copy = Open(UPDATER_COPY, MODE_NEWFILE);
    if (!copy)
        return dos_problem(error, "Could not create", UPDATER_COPY, IoErr());
    struct identity written, checked;
    bool ok = program_identity(self->destination, copy, &written, self->progress, error);
    if (!Close(copy) && ok)
        ok = dos_problem(error, "Could not finish", UPDATER_COPY, IoErr());
    if (!ok || !program_identity(UPDATER_COPY, 0, &checked, self->progress, error))
        return false;
    if (!same_program(&written, &self->original) || !same_program(&checked, &self->original))
        return problem(error, "The emergency updater copy differs from the original.");
    if (!SetComment(UPDATER_COPY, self->live.comment) ||
        !SetProtection(UPDATER_COPY, self->live.protection & ~FIBF_DELETE))
        return dos_problem(error, "Could not set metadata on", UPDATER_COPY, IoErr());
    if (!flush_system(error))
        return false;
    if (!Rename(UPDATER_COPY, UPDATER_FALLBACK))
        return dos_problem(error, "Could not checkpoint", UPDATER_FALLBACK, IoErr());
    if (!SetProtection(UPDATER_FALLBACK, self->live.protection))
        return dos_problem(error, "Could not preserve protection on", UPDATER_FALLBACK, IoErr());
    return update_log(error, "Verified emergency updater copy at %s.", UPDATER_FALLBACK);
}

static bool retire_updater(void *context, bool duplicate, struct problem *error)
{
    struct self_update *self = context;
    if (duplicate) {
        bool retained;
        return delete_target(self->destination, &self->live, false, &retained, error);
    }
    if (Rename(self->destination, UPDATER_DISPLACED))
        return true;
    LONG code = IoErr();
    if (code != ERROR_DELETE_PROTECTED || !(self->live.protection & FIBF_DELETE))
        return dos_problem(error, "Could not move the installed updater", self->destination, code);
    if (!SetProtection(self->destination, self->live.protection & ~FIBF_DELETE))
        return dos_problem(error, "Could not unlock protection on", self->destination, IoErr());
    bool moved = Rename(self->destination, UPDATER_DISPLACED);
    code = IoErr();
    const char *original = moved ? UPDATER_DISPLACED : self->destination;
    if (!SetProtection((STRPTR)original, self->live.protection))
        return dos_problem(error, "Could not restore protection on", original, IoErr());
    return moved || dos_problem(error, "Could not move the installed updater", self->destination, code);
}

static bool install_updater(void *context, struct problem *error)
{
    struct self_update *self = context;
    if ((self->operation->protection & FIBF_DELETE) &&
        !SetProtection(self->ready, self->operation->protection & ~FIBF_DELETE))
        return dos_problem(error, "Could not prepare the replacement for renaming", self->ready, IoErr());
    return Rename(self->ready, self->destination) ||
           dos_problem(error, "Could not promote the replacement to", self->destination, IoErr());
}

static bool restore_updater(void *context, struct problem *error)
{
    struct self_update *self = context;
    struct target live, displaced;
    if (!program_path(self->physical, self->destination, &live, error) ||
        !program_path(self->physical, UPDATER_DISPLACED, &displaced, error))
        return false;
    if (live.present)
        return true;
    const char *source = displaced.present ? UPDATER_DISPLACED : UPDATER_FALLBACK;
    if (!Rename((STRPTR)source, self->destination))
        return dos_problem(error, "Could not restore the original updater from", source, IoErr());
    return flush_system(error);
}

static bool flush_updater(void *context, struct problem *error)
{
    (void)context;
    return flush_system(error);
}

static bool stage_updater(struct self_update *self, const char *physical, const struct operation *op,
                          size_t index, const struct offline_progress *progress, struct problem *error)
{
    self->physical = physical;
    self->operation = op;
    self->progress = progress;
    snprintf(self->destination, sizeof(self->destination), "SYS:%s", op->path);
    extracted_path(self->ready, index);
    struct target ready;
    struct promotion state;
    struct identity identity;
    if (op->protection & (FIBF_EXECUTE | FIBF_READ | FIBF_SCRIPT))
        return problem(error, "The replacement must be a readable, executable Amiga program.");
    if (!program_path(physical, self->ready, &ready, error) ||
        !program_identity(self->ready, 0, &identity, progress, error))
        return false;
    if (!same_program(&identity, &op->file))
        return problem(error, "SHA-256 or size mismatch for the staged BCWBUpdate replacement.");
    if (!describe_promotion(self, &state, error))
        return false;
    if ((state.live == LIVE_MISSING && !state.saved) || state.live == LIVE_UNEXPECTED ||
        (!state.saved && state.displaced))
        return problem(error, "Cannot identify a launchable original BCWBUpdate or its saved copy. See " RECOVERY_HELP ".");
    return true;
}

static bool replace_updater(struct self_update *self, struct problem *error)
{
    struct promotion state;
    struct identity ready, installed;
    struct identity original = self->original;
    if (!program_identity(self->ready, 0, &ready, self->progress, error))
        return false;
    if (!same_program(&ready, &self->operation->file))
        return problem(error, "The staged updater executable changed before promotion.");
    if (!describe_promotion(self, &state, error))
        return false;
    if (!same_program(&original, &self->original))
        return problem(error, "The original updater changed during this step. See " RECOVERY_HELP ".");
    if (!metadata(self->ready, self->operation, error))
        return false;
    const struct promotion_io io = {
        self, save_updater, retire_updater, install_updater, restore_updater, flush_updater
    };
    if (!promote_updater(state, &io, error) ||
        !program_identity(self->destination, 0, &installed, self->progress, error))
        return false;
    if (!same_program(&installed, &self->operation->file))
        return problem(error, "Installed updater does not match the verified replacement. See " RECOVERY_HELP ".");
    return metadata(self->destination, self->operation, error) && flush_system(error) &&
           update_log(error, "Promoted and verified %s. Relaunch is required.", self->destination);
}

static bool remove_destination(const char *physical, const char *path, const struct operation *op,
                               const struct target *entry, struct problem *error)
{
    if (op->after_drawer) {
        char drawer[DEST_CAP];
        snprintf(drawer, sizeof(drawer), "SYS:%s", op->after_drawer);
        struct target parent;
        if (!inspect(physical, drawer, &parent, error))
            return false;
        if (parent.present && parent.type > 0)
            return update_log(error, "Kept %s because %s remains.", path, drawer);
    }
    if (!entry->present)
        return update_log(error, "Skipped absent removal %s.", path);
    if ((entry->type > 0) != op->directory) {
        if (op->conversion)
            return update_log(error, "Skipped removal of the old type at %s. Apply the paired addition.", path);
        return problem(error, "%s has a different file or drawer type from the recorded removal.", path);
    }
    bool retained;
    if (!delete_target(path, entry, op->directory, &retained, error))
        return false;
    return update_log(error, retained ? "Kept nonempty drawer %s." : "Removed %s.", path);
}

static bool install_destination(const char *physical, const struct operation *op, size_t index,
                                const struct offline_progress *progress, struct problem *error)
{
    if (!valid_path(op->path))
        return problem(error, "Invalid installed path: %s.", op->path);
    char path[DEST_CAP];
    snprintf(path, sizeof(path), "SYS:%s", op->path);
    bool found;
    struct target entry = {0};
    if (!parents(physical, path, op->action != REMOVE_FILE, &found, error))
        return false;
    if (!found)
        return update_log(error, "Skipped absent removal SYS:%s.", op->path);
    if (!inspect(physical, path, &entry, error))
        return false;
    if (op->action == REMOVE_FILE)
        return remove_destination(physical, path, op, &entry, error);
    if (op->directory && entry.present && entry.type > 0)
        return update_log(error, "Kept drawer %s for metadata update.", path);

    char staged[PATH_CAP];
    if (!op->directory) {
        extracted_path(staged, index);
        if (!recheck_extracted(staged, &op->file, progress, error))
            return false;
    }
    bool retained;
    if (entry.present && !delete_target(path, &entry, false, &retained, error))
        return false;
    if (op->directory)
        return make_drawer(path, error) && update_log(error, "Created drawer %s.", path);
    if (!Rename(staged, path))
        return dos_problem(error, "Could not install", path, IoErr());
    return metadata(path, op, error) && update_log(error, "Installed %s.", path);
}

static bool durable_matches(const struct recovery *record, struct problem *error)
{
    struct recovery actual;
    char version[VERSION_CAP];
    if (!load_recovery(&actual, version, error))
        return false;
    bool matches = actual.count == record->count && actual.current == record->current &&
                   actual.backup == record->backup && !strcmp(version, record->steps[record->current].from);
    for (size_t i = 0; matches && i < actual.count; ++i) {
        const struct step *a = &actual.steps[i], *b = &record->steps[i];
        matches = !strcmp(a->from, b->from) && !strcmp(a->to, b->to) && a->updater == b->updater &&
                  a->archive.size == b->archive.size && !memcmp(a->archive.digest, b->archive.digest, sizeof(a->archive.digest));
    }
    free(actual.steps);
    return matches || problem(error, "The installed version or operation record changed. See " RECOVERY_HELP ".");
}

static void show_progress(const struct apply_progress *progress, const struct recovery *record,
                          unsigned percent, const char *message)
{
    if (progress->step)
        progress->step(progress->archive.context, &record->steps[record->current],
                       record->current, record->count, percent, message);
}

static bool hook(const struct hook *item, const struct recovery *record, const struct apply_progress *progress,
                 unsigned percent, struct problem *error)
{
    show_progress(progress, record, percent, item->path);
    return update_log(error, "Running %s.", item->path) && execute_hook(item, &progress->archive, error) &&
           update_log(error, "%s completed.", item->path);
}

static bool apply_step(struct recovery *record, const struct apply_progress *progress,
                       const char *physical, struct problem *error)
{
    const struct step *step = &record->steps[record->current];
    if (!durable_matches(record, error) ||
        !update_log(error, "Checking update %s to %s.", step->from, step->to))
        return false;
    struct manifest manifest;
    show_progress(progress, record, 0, "Extracting and verifying this release.");
    if (!extract_step(record, &progress->archive, &manifest, error))
        return false;
    struct self_update self;
    bool ok = true;
    if (step->updater) {
        size_t position;
        const struct operation *replacement = updater_operation(&manifest, &position);
        if (record->current + 1 != record->count || !replacement)
            ok = problem(error, "The final updater step has no valid replacement.");
        else
            ok = stage_updater(&self, physical, replacement, position, &progress->archive, error);
    }
    if (ok)
        ok = update_log(error, "Verified archive, files and hooks for %s.", step->to);
    for (size_t i = 0; ok && i < manifest.hook_count; ++i)
        if (!strcmp(manifest.hooks[i].path, "PreInstall"))
            ok = hook(&manifest.hooks[i], record, progress, 10, error);
    for (size_t i = 0; ok && i < manifest.operation_count; ++i) {
        const struct operation *op = &manifest.operations[i];
        if (step->updater && !path_order(op->path, UPDATER_REL))
            continue;
        char message[PATH_CAP + 16];
        snprintf(message, sizeof(message), "%s %s", action_name(op->action), op->path);
        show_progress(progress, record, 15 + (unsigned)(i * 73 / manifest.operation_count), message);
        ok = install_destination(physical, op, i, &progress->archive, error);
    }
    /* Finish deepest directory metadata first, after all file writes beneath it. */
    for (size_t i = manifest.operation_count; ok && i > 0; --i) {
        const struct operation *op = &manifest.operations[i - 1];
        if (!op->directory || op->action == REMOVE_FILE ||
            (step->updater && !path_order(op->path, UPDATER_REL)))
            continue;
        char path[DEST_CAP];
        snprintf(path, sizeof(path), "SYS:%s", op->path);
        ok = metadata(path, op, error);
    }
    for (size_t i = 0; ok && i < manifest.hook_count; ++i)
        if (!strcmp(manifest.hooks[i].path, "PostInstall"))
            ok = hook(&manifest.hooks[i], record, progress, 90, error);
    if (ok && step->updater) {
        show_progress(progress, record, 94, "Replacing BCWBUpdate.");
        ok = replace_updater(&self, error);
    }
    free_manifest(&manifest);
    if (!ok)
        return false;
    show_progress(progress, record, 96, "Recording the installed version.");
    return complete_step(record, error) && update_log(error, "Installed BCWB %s.", step->to) && clean_step(error);
}

bool apply_pending(struct recovery *record, const struct apply_progress *progress, struct problem *error)
{
    char physical[DEST_CAP];
    if (!system_name(physical, error))
        return false;
    while (record->current < record->count) {
        if (!apply_step(record, progress, physical, error))
            return false;
    }
    return true;
}

static bool clear_updater_copies(const struct recovery *record, struct problem *error)
{
    const char *const paths[] = {UPDATER_COPY, UPDATER_DISPLACED, UPDATER_FALLBACK};
    struct target copies[sizeof(paths) / sizeof(paths[0])];
    char physical[DEST_CAP];
    if (!system_name(physical, error))
        return false;
    bool present = false;
    for (unsigned i = 0; i < sizeof(paths) / sizeof(paths[0]); ++i) {
        if (!program_path(physical, paths[i], &copies[i], error))
            return false;
        present |= copies[i].present;
    }
    if (!present)
        return true;
    struct manifest manifest;
    if (!retained_final_manifest(record, &manifest, error))
        return false;
    size_t index;
    const struct operation *op = updater_operation(&manifest, &index);
    struct identity installed;
    struct target live;
    bool ok = op && program_path(physical, UPDATER_PATH, &live, error) &&
              program_identity(UPDATER_PATH, 0, &installed, NULL, error) &&
              same_program(&installed, &op->file);
    free_manifest(&manifest);
    if (!ok)
        return problem(error, "Cannot verify the committed BCWBUpdate. Keep " UPDATER_FALLBACK
                       " and see " RECOVERY_HELP ".");
    for (unsigned i = 0; i < sizeof(paths) / sizeof(paths[0]); ++i) {
        bool retained;
        if (copies[i].present && !delete_target(paths[i], &copies[i], false, &retained, error))
            return false;
    }
    return flush_system(error);
}

bool finish_operation(const struct recovery *record, struct problem *error)
{
    if (!record->count || record->current != record->count)
        return problem(error, "Cannot clear an incomplete update operation.");
    return (!record->steps[record->count - 1].updater || clear_updater_copies(record, error)) &&
           clear_installed_downloads(record, error) &&
           clean_operation(record->count, error) &&
           update_log(error, "Operation completed at BCWB %s.", record->steps[record->count - 1].to) &&
           clear_recovery(error);
}
