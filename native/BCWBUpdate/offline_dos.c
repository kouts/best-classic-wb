#include "offline_dos.h"
#include "download.h"
#include "vendor/wjcryptlib/WjCryptLib_Sha256.h"

#include <dos/dos.h>
#include <dos/dostags.h>
#include <dos/dosextens.h>
#include <proto/dos.h>
#include <proto/exec.h>

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define WORK_ROOT "SYS:Temp/BCWBUpdate"
#define ONLINE_MARKER OP_ROOT "/Online"
#define ONLINE_MAGIC "BCWBUpdate online\n"
#define BUFFER_SIZE (16 * 1024)

enum scratch_file { OUTER, NESTED, MANIFEST, MEMBER, SELECTOR, INCOMING, SCRATCH_COUNT };
static const char *const names[SCRATCH_COUNT] = {
    "source.lha", "step.lha", "manifest.json", "member", "selector", "incoming"
};

struct workspace {
    char directory[84];
    char files[SCRATCH_COUNT][100];
    unsigned char *buffer;
    const struct offline_progress *progress;
    const struct online_progress *online_progress;
    const char *outer, *nested;
    char retained_path[PATH_CAP];
    size_t retained;
    uint64_t block;
    char cached_path[PATH_CAP];
    BPTR cache_lock;
    bool made_root, made_directory, retain_packages, made_operation;
};

struct lha_job {
    struct Task *caller;
    const char *command, *output;
    bool hook;
    ULONG signal;
    LONG result;
    volatile bool done;
};

/* Each instance runs one LhA command at a time. The child borrows the caller's job. */
static struct lha_job *volatile lha_job;

static LONG archive_process(void)
{
    struct lha_job *job = lha_job;
    LONG result = -1;
    if (job->hook) {
        BPTR root = Lock("SYS:", ACCESS_READ);
        BPTR log = Open((STRPTR)job->output, MODE_READWRITE);
        if (root && log && Seek(log, 0, OFFSET_END) != -1) {
            BPTR previous = CurrentDir(root);
            struct TagItem tags[] = {
                {SYS_InName, (ULONG)"NIL:"}, {SYS_Output, (ULONG)log}, {TAG_DONE, 0}
            };
            result = SystemTagList((STRPTR)job->command, tags);
            CurrentDir(previous);
        }
        if (log && !Close(log) && result == 0)
            result = -1;
        if (root)
            UnLock(root);
    } else {
        struct TagItem tags[] = {
            {SYS_InName, (ULONG)"NIL:"}, {SYS_OutName, (ULONG)job->output}, {TAG_DONE, 0}
        };
        result = SystemTagList((STRPTR)job->command, tags);
    }
    /* Return to DOS before the caller can close the application and unload this entry point. */
    Forbid();
    job->result = result;
    job->done = true;
    Signal(job->caller, job->signal);
    return RETURN_OK;
}

static bool run_archive_process(const struct offline_progress *progress, const char *command,
                                const char *output, bool hook, LONG *result, struct problem *error)
{
    BYTE signal = AllocSignal(-1);
    if (signal < 0)
        return problem(error, "Could not allocate a signal for the %s.", hook ? "install hook" : "LhA reader");
    struct lha_job job = {
        .caller = FindTask(NULL), .command = command, .output = output, .hook = hook, .signal = 1UL << signal
    };
    lha_job = &job;
    bool started = CreateNewProcTags(NP_Entry, archive_process, NP_Name, "BCWBUpdate command",
        NP_StackSize, 16384, NP_WindowPtr, -1, NP_Input, 0, NP_Output, 0, TAG_DONE) != NULL;
    if (started) {
        while (!job.done) {
            if (progress && progress->wait)
                progress->wait(progress->context, job.signal);
            else
                Wait(job.signal);
        }
        *result = job.result;
    }
    lha_job = NULL;
    SetSignal(0, job.signal);
    FreeSignal(signal);
    return started || problem(error, "Could not start the %s process (DOS error %ld).",
                              hook ? "install hook" : "LhA reader", (long)IoErr());
}

static bool was_cancelled(void *context)
{
    const struct workspace *work = context;
    return work->progress && work->progress->cancelled && work->progress->cancelled(work->progress->context);
}

static void status(struct workspace *work, const char *message)
{
    if (work->progress && work->progress->status)
        work->progress->status(work->progress->context, message);
}

static bool cancel_check(struct workspace *work, struct problem *error)
{
    return !was_cancelled(work) || problem(error, "Preview cancelled.");
}

static bool disk_space(const char *path, uint64_t *available, uint64_t *block, struct problem *error)
{
    BPTR lock = Lock((STRPTR)path, ACCESS_READ);
    struct InfoData info __attribute__((aligned(4)));
    if (!lock)
        return problem(error, "Could not locate %s for the disk space check (DOS error %ld).", path, (long)IoErr());
    bool ok = Info(lock, &info) && info.id_BytesPerBlock > 0 && info.id_NumBlocksUsed >= 0 &&
              info.id_NumBlocks >= info.id_NumBlocksUsed;
    UnLock(lock);
    if (!ok)
        return problem(error, "Could not determine available disk space on %s.", path);
    *block = (uint64_t)info.id_BytesPerBlock;
    *available = (info.id_NumBlocks - info.id_NumBlocksUsed) * *block;
    return true;
}

static bool check_scratch_space(struct workspace *work, uint64_t size, struct problem *error)
{
    uint64_t free_space, block;
    if (!disk_space(work->directory, &free_space, &block, error))
        return false;
    if (free_space >= allocated_data(size, block) + block * 3)
        return true;
    return problem(error, "Not enough space in " WORK_ROOT " to verify this file. Free disk space and try again.");
}

static bool check_drawer(BPTR lock, BPTR parent, const char *path, const char *expected,
                         struct problem *error)
{
    struct FileInfoBlock info __attribute__((aligned(4)));
    if (!Examine(lock, &info))
        return problem(error, "Could not examine %s (DOS error %ld).", path, (long)IoErr());
    if (info.fib_DirEntryType <= 0)
        return problem(error, "%s is not a drawer.", path);
    char actual[PATH_CAP];
    if (!NameFromLock(lock, actual, sizeof(actual)))
        return problem(error, "Could not resolve %s (DOS error %ld).", path, (long)IoErr());
    if (path_order(expected, actual))
        return problem(error, "%s resolves to %s. Expected %s.", path, actual, expected);
    BPTR actual_parent = ParentDir(lock);
    if (!actual_parent)
        return problem(error, "Could not lock the parent of %s (DOS error %ld).", path, (long)IoErr());
    LONG relationship = SameLock(actual_parent, parent);
    UnLock(actual_parent);
    return relationship == LOCK_SAME ||
           problem(error, "%s is outside its expected parent drawer.", path);
}

static BPTR lock_workspace_root(struct workspace *work, struct problem *error)
{
    BPTR created = CreateDir(WORK_ROOT);
    if (created) {
        work->made_root = true;
        /* AmigaDOS returns an exclusive creation lock. Inspect using a fresh read lock. */
        UnLock(created);
    } else if (IoErr() != ERROR_OBJECT_EXISTS) {
        problem(error, "Could not create " WORK_ROOT " (DOS error %ld).", (long)IoErr());
        return 0;
    }
    BPTR root = Lock(WORK_ROOT, ACCESS_READ);
    if (!root)
        problem(error, "Could not read-lock " WORK_ROOT " (DOS error %ld).", (long)IoErr());
    return root;
}

static bool validate_workspace_root(struct workspace *work, struct problem *error)
{
    char expected[PATH_CAP];
    BPTR system = Lock("SYS:", ACCESS_READ);
    if (!system)
        return problem(error, "Could not read-lock SYS: (DOS error %ld).", (long)IoErr());
    if (!NameFromLock(system, expected, sizeof(expected)) || !AddPart(expected, "Temp", sizeof(expected))) {
        LONG code = IoErr();
        UnLock(system);
        return problem(error, "Could not form the system-disk path of SYS:Temp (DOS error %ld).", (long)code);
    }
    BPTR temp = Lock("SYS:Temp", ACCESS_READ);
    if (!temp) {
        LONG code = IoErr();
        UnLock(system);
        return problem(error, "Could not read-lock SYS:Temp (DOS error %ld).", (long)code);
    }
    bool ok = check_drawer(temp, system, "SYS:Temp", expected, error);
    UnLock(system);
    if (ok && !AddPart(expected, "BCWBUpdate", sizeof(expected)))
        ok = problem(error, "Could not append BCWBUpdate to the physical SYS:Temp path (DOS error %ld).",
                     (long)IoErr());
    if (ok) {
        BPTR root = lock_workspace_root(work, error);
        ok = root && check_drawer(root, temp, WORK_ROOT, expected, error);
        if (root)
            UnLock(root);
    }
    UnLock(temp);
    return ok;
}

static bool setup_workspace(struct workspace *work, struct problem *error)
{
    if (!validate_workspace_root(work, error))
        return false;
    struct DateStamp stamp;
    DateStamp(&stamp);
    unsigned long time = (unsigned long)stamp.ds_Minute * 3000 + (unsigned long)stamp.ds_Tick;
    for (unsigned i = 0; i < 64; ++i) {
        snprintf(work->directory, sizeof(work->directory), WORK_ROOT "/preview-%lx-%u", time, i);
        BPTR drawer = CreateDir(work->directory);
        if (drawer) {
            UnLock(drawer);
            work->made_directory = true;
            for (unsigned f = 0; f < SCRATCH_COUNT; ++f)
                snprintf(work->files[f], sizeof(work->files[f]), "%s/%s", work->directory, names[f]);
            work->outer = work->files[OUTER];
            work->nested = work->files[NESTED];
            work->buffer = malloc(BUFFER_SIZE);
            return work->buffer || problem(error, "Out of memory allocating the archive verification buffer.");
        }
        if (IoErr() != ERROR_OBJECT_EXISTS)
            break;
    }
    return problem(error, "Could not create a private preview drawer (DOS error %ld).", (long)IoErr());
}

static bool remove_file(const char *path)
{
    return DeleteFile((STRPTR)path) || IoErr() == ERROR_OBJECT_NOT_FOUND;
}

static bool cleanup_workspace(struct workspace *work)
{
    bool ok = true;
    if (work->cache_lock)
        UnLock(work->cache_lock);
    if (work->made_directory) {
        for (unsigned i = 0; i < SCRATCH_COUNT; ++i) {
            if (!remove_file(work->files[i]))
                ok = false;
        }
        if (!DeleteFile(work->directory))
            ok = false;
    }
    if (work->made_root)
        DeleteFile(WORK_ROOT);
    free(work->buffer);
    return ok;
}

static bool size_of(BPTR file, uint32_t *size)
{
    struct FileInfoBlock info __attribute__((aligned(4)));
    if (!ExamineFH(file, &info) || info.fib_DirEntryType >= 0 || info.fib_Size < 0)
        return false;
    *size = (uint32_t)info.fib_Size;
    return true;
}

static bool copy_archive(struct workspace *work, BPTR input, uint32_t expected, const char *path,
                         struct identity *identity, struct problem *error)
{
    if (!check_scratch_space(work, expected, error))
        return false;
    BPTR output = Open((STRPTR)path, MODE_NEWFILE);
    if (!output)
        return problem(error, "Could not stage the selected LHA (DOS error %ld).", (long)IoErr());
    bool ok = true;
    uint32_t remaining = expected;
    Sha256Context sha;
    SHA256_HASH digest;
    Sha256Initialise(&sha);
    while (remaining) {
        if (!cancel_check(work, error)) {
            ok = false;
            break;
        }
        LONG want = remaining > BUFFER_SIZE ? BUFFER_SIZE : (LONG)remaining;
        LONG got = Read(input, work->buffer, want);
        if (got <= 0 || Write(output, work->buffer, got) != got) {
            ok = problem(error, "Could not copy the selected LHA to the working drawer (DOS error %ld).",
                         (long)IoErr());
            break;
        }
        Sha256Update(&sha, work->buffer, (uint32_t)got);
        remaining -= (uint32_t)got;
    }
    if (ok && Read(input, work->buffer, 1) != 0)
        ok = problem(error, "The selected archive changed or could not be read.");
    if (!Close(output) && ok)
        ok = problem(error, "Could not finish staging the selected LHA (DOS error %ld).", (long)IoErr());
    if (ok) {
        Sha256Finalise(&sha, &digest);
        identity->size = expected;
        memcpy(identity->digest, digest.bytes, sizeof(identity->digest));
    }
    return ok;
}

static bool select_member(struct workspace *work, const char *member, struct problem *error)
{
    /* Command arguments contain only paths generated here. LhA reads one quoted selector from disk. */
    if (strpbrk(member, "\"*\r\n") || !*member)
        return problem(error, "Invalid archive member selector.");
    BPTR list = Open(work->files[SELECTOR], MODE_NEWFILE);
    if (!list)
        return problem(error, "Could not create the LhA selector (DOS error %ld).", (long)IoErr());
    LONG length = (LONG)strlen(member);
    bool ok = Write(list, (APTR)"\"", 1) == 1 && Write(list, (APTR)member, length) == length &&
              Write(list, (APTR)"\"\n", 2) == 2;
    bool closed = Close(list);
    return (ok && closed) || problem(error, "Could not write the LhA selector.");
}

static bool extract(struct workspace *work, bool nested, const char *member, const char *target,
                    struct problem *error)
{
    if (!cancel_check(work, error) || !select_member(work, member, error))
        return false;
    status(work, member);
    char command[PATH_CAP + 160];
    int length = snprintf(command, sizeof(command), "C:LhA -x2 -Qw p \"%s\" \"-i%s\"",
                          nested ? work->nested : work->outer, work->files[SELECTOR]);
    if (length < 0 || (size_t)length >= sizeof(command))
        return problem(error, "Could not form the LhA command.");
    LONG result = -1;
    if (!run_archive_process(work->progress, command, target, false, &result, error) || !cancel_check(work, error))
        return false;
    return result == 0 || problem(error, "LhA could not read %s (return code %ld). Check the archive and C:LhA.",
                                  member, (long)result);
}

static char *load_manifest(void *context, bool nested, size_t *length, struct problem *error)
{
    struct workspace *work = context;
    if (!check_scratch_space(work, work->block, error) ||
        !extract(work, nested, "manifest.json", work->files[MANIFEST], error))
        return NULL;
    BPTR file = Open(work->files[MANIFEST], MODE_OLDFILE);
    uint32_t size;
    char *data = NULL;
    if (!file || !size_of(file, &size) || !size || size > MANIFEST_LIMIT) {
        problem(error, "LhA did not supply a readable manifest within the 1 MiB preview limit.");
    } else {
        data = malloc(size);
        if (!data) {
            problem(error, "Out of memory reading manifest.json.");
        } else if (Read(file, data, size) != (LONG)size) {
            problem(error, "Could not read the extracted manifest.");
            free(data);
            data = NULL;
        } else {
            *length = size;
        }
    }
    if (file)
        Close(file);
    remove_file(work->files[MANIFEST]);
    return data;
}

static bool digest_file(struct workspace *work, BPTR file, const char *name, uint32_t size,
                        SHA256_HASH *digest, struct problem *error)
{
    Sha256Context sha;
    Sha256Initialise(&sha);
    while (size) {
        if (!cancel_check(work, error))
            return false;
        LONG want = size > BUFFER_SIZE ? BUFFER_SIZE : (LONG)size;
        LONG got = Read(file, work->buffer, want);
        if (got <= 0)
            return problem(error, "Could not read %s for SHA-256 verification.", name);
        Sha256Update(&sha, work->buffer, (uint32_t)got);
        size -= (uint32_t)got;
    }
    if (Read(file, work->buffer, 1) != 0)
        return problem(error, "File size changed or a read failed for %s.", name);
    Sha256Finalise(&sha, digest);
    return true;
}

static bool hash_member(struct workspace *work, BPTR file, const char *name, const struct identity *expected,
                        struct problem *error)
{
    uint32_t size;
    if (!size_of(file, &size) || size != expected->size)
        return problem(error, "Size mismatch for %s.", name);
    SHA256_HASH digest;
    if (!digest_file(work, file, name, size, &digest, error))
        return false;
    return !memcmp(digest.bytes, expected->digest, sizeof(digest.bytes)) ||
           problem(error, "SHA-256 mismatch for %s. Obtain a fresh copy of the archive.", name);
}

static bool verify_member(void *context, bool nested, const char *name, const struct identity *expected,
                          bool save_step, struct problem *error)
{
    struct workspace *work = context;
    const char *target = work->files[save_step ? NESTED : MEMBER];
    if (work->retain_packages && save_step) {
        package_path(work->retained_path, work->retained++);
        target = work->retained_path;
        work->nested = target;
    }
    if (!remove_file(target))
        return problem(error, "Could not remove the previous verification file (DOS error %ld).", (long)IoErr());
    if (!check_scratch_space(work, expected->size, error) || !extract(work, nested, name, target, error))
        return false;
    BPTR file = Open((STRPTR)target, MODE_OLDFILE);
    if (!file)
        return problem(error, "LhA returned no readable data for %s.", name);
    bool verified = hash_member(work, file, name, expected, error);
    Close(file);
    if (verified && save_step && work->retain_packages && !SetProtection((STRPTR)target, FIBF_WRITE))
        return problem(error, "Could not make retained archive %s read-only (DOS error %ld).", name, (long)IoErr());
    if (!save_step && !remove_file(target) && verified)
        return problem(error, "Could not clear the verification file (DOS error %ld).", (long)IoErr());
    return verified;
}

static bool installed_info(void *context, const char *relative, uint32_t *size, bool *exists,
                           struct problem *error)
{
    (void)context;
    char path[PATH_CAP + sizeof("SYS:")];
    snprintf(path, sizeof(path), "SYS:%s", relative);
    BPTR lock = Lock(path, ACCESS_READ);
    *size = 0;
    *exists = lock != 0;
    if (!lock) {
        LONG code = IoErr();
        return code == ERROR_OBJECT_NOT_FOUND || code == ERROR_DIR_NOT_FOUND || code == ERROR_OBJECT_WRONG_TYPE ||
               problem(error, "Could not inspect %s for the backup estimate (DOS error %ld).", path, (long)code);
    }
    struct FileInfoBlock info __attribute__((aligned(4)));
    bool ok = Examine(lock, &info) && (info.fib_DirEntryType > 0 || info.fib_Size >= 0);
    if (ok && info.fib_DirEntryType < 0)
        *size = (uint32_t)info.fib_Size;
    UnLock(lock);
    return ok || problem(error, "Could not measure %s for the backup estimate.", path);
}

static bool create_operation(struct workspace *work, bool online, struct problem *error)
{
    BPTR drawer = CreateDir(OP_ROOT);
    if (!drawer)
        return problem(error, "Could not create " OP_ROOT " (DOS error %ld). Check the recovery guide if it already exists.",
                       (long)IoErr());
    work->made_operation = true;
    UnLock(drawer);
    if (!online)
        return true;
    BPTR file = Open(ONLINE_MARKER, MODE_NEWFILE);
    if (!file)
        return problem(error, "Could not create the online operation marker.");
    LONG written = Write(file, (APTR)ONLINE_MAGIC, sizeof(ONLINE_MAGIC) - 1);
    bool closed = Close(file);
    return (written == sizeof(ONLINE_MAGIC) - 1 && closed) ||
           problem(error, "Could not write the online operation marker.");
}

static bool local_archive(const char *path, const char *version, const struct offline_progress *progress,
                          const struct preview *approved, struct preview *preview,
                          struct workspace *work, struct problem *error)
{
    memset(preview, 0, sizeof(*preview));
    work->progress = progress;
    BPTR input = Open((STRPTR)path, MODE_OLDFILE);
    uint32_t bytes;
    if (!input || !size_of(input, &bytes) || !bytes) {
        if (input)
            Close(input);
        return problem(error, "Select a readable, nonempty local LHA file.");
    }
    uint64_t available;
    struct identity source;
    status(work, "Copying the selected archive to disk.");
    bool ok = disk_space("SYS:", &available, &work->block, error) && setup_workspace(work, error) &&
              copy_archive(work, input, bytes, work->files[OUTER], &source, error);
    Close(input);
    if (ok && approved &&
        (source.size != approved->source.size || memcmp(source.digest, approved->source.digest, sizeof(source.digest))))
        ok = problem(error, "The selected archive changed since preview. Open it again before installing.");
    if (ok && work->retain_packages)
        ok = create_operation(work, false, error);
    if (ok) {
        struct preview_io io = {work, load_manifest, verify_member, installed_info, was_cancelled};
        ok = build_preview(version, bytes, available, work->block, &io, preview, error);
        if (ok)
            preview->source = source;
    }
    return ok;
}

bool preview_local(const char *path, const char *version, const struct offline_progress *progress,
                   struct preview *preview, struct problem *error)
{
    struct workspace work = {0};
    bool ok = local_archive(path, version, progress, NULL, preview, &work, error);
    if (!cleanup_workspace(&work) && ok) {
        free_preview(preview);
        ok = problem(error, "Could not clear the working files in %s.", work.directory);
    }
    return ok;
}

static bool checked_child(BPTR parent, BPTR child, const char *component, const char *path, struct problem *error)
{
    char expected[PATH_CAP];
    if (!NameFromLock(parent, expected, sizeof(expected)) || !AddPart(expected, (STRPTR)component, sizeof(expected)))
        return problem(error, "Could not form the physical path of %s (DOS error %ld).", path, (long)IoErr());
    return check_drawer(child, parent, path, expected, error);
}

static bool checked_file(const char *path, bool *found, struct problem *error)
{
    BPTR file = Lock((STRPTR)path, ACCESS_READ);
    *found = file != 0;
    if (!file) {
        LONG code = IoErr();
        return code == ERROR_OBJECT_NOT_FOUND || code == ERROR_DIR_NOT_FOUND ||
               problem(error, "Could not check %s (DOS error %ld).", path, (long)code);
    }
    BPTR system = Lock("SYS:", ACCESS_READ);
    char expected[PATH_CAP], actual[PATH_CAP];
    struct FileInfoBlock info __attribute__((aligned(4)));
    bool ok = system && Examine(file, &info) && info.fib_DirEntryType == ST_FILE &&
              NameFromLock(system, expected, sizeof(expected)) && AddPart(expected, (STRPTR)path + 4, sizeof(expected)) &&
              NameFromLock(file, actual, sizeof(actual)) && !path_order(expected, actual);
    if (system)
        UnLock(system);
    UnLock(file);
    return ok || problem(error, "Expected a regular file at the physical system path %s.", path);
}

static bool open_downloads(bool create, bool *found, struct problem *error)
{
    BPTR directory = Lock(CACHE_ROOT, ACCESS_READ);
    if (!directory && IoErr() == ERROR_OBJECT_NOT_FOUND && create) {
        BPTR created = CreateDir(CACHE_ROOT);
        if (created) {
            UnLock(created);
            directory = Lock(CACHE_ROOT, ACCESS_READ);
        }
    }
    *found = directory != 0;
    if (!directory) {
        LONG code = IoErr();
        return (!create && (code == ERROR_OBJECT_NOT_FOUND || code == ERROR_DIR_NOT_FOUND)) ||
               problem(error, "Could not open the download cache (DOS error %ld).", (long)code);
    }
    BPTR root = Lock(WORK_ROOT, ACCESS_READ);
    bool ok = root && checked_child(root, directory, "Downloads", CACHE_ROOT, error);
    if (!root)
        problem(error, "Could not verify the parent of the download cache.");
    if (root)
        UnLock(root);
    UnLock(directory);
    return ok;
}

static bool cache_valid(void *context, const char *path, const struct identity *expected, bool *valid,
                        struct problem *error)
{
    struct workspace *work = context;
    bool found;
    *valid = false;
    if (!checked_file(path, &found, error))
        return false;
    if (!found)
        return true;
    BPTR file = Open((STRPTR)path, MODE_OLDFILE);
    if (!file)
        return problem(error, "Could not read %s (DOS error %ld).", path, (long)IoErr());
    uint32_t size;
    SHA256_HASH digest;
    bool ok = size_of(file, &size);
    if (!ok)
        problem(error, "Could not determine the size of %s.", path);
    else if (size == expected->size) {
        ok = digest_file(work, file, path, size, &digest, error);
        *valid = ok && !memcmp(digest.bytes, expected->digest, sizeof(digest.bytes));
    }
    Close(file);
    return ok;
}

static bool cache_publish(void *context, const char *path, struct problem *error)
{
    struct workspace *work = context;
    bool found;
    if (!checked_file(path, &found, error))
        return false;
    if (!SetProtection(work->files[INCOMING], FIBF_WRITE))
        return problem(error, "Could not make the verified download read-only (DOS error %ld).", (long)IoErr());
    if (found && !remove_file(path))
        return problem(error, "Could not remove the invalid cache entry (DOS error %ld).", (long)IoErr());
    return Rename(work->files[INCOMING], (STRPTR)path) ||
           problem(error, "Could not cache the verified download (DOS error %ld).", (long)IoErr());
}

static bool cache_discard(void *context, struct problem *error)
{
    struct workspace *work = context;
    return remove_file(work->files[INCOMING]) ||
           problem(error, "Could not clear the partial download (DOS error %ld).", (long)IoErr());
}

static bool cache_space(void *context, uint64_t *available, uint64_t *block, struct problem *error)
{
    const struct workspace *work = context;
    return disk_space(work->directory, available, block, error);
}

static void cache_progress(void *context, const struct step *step, uint64_t done, uint64_t total, uint32_t bytes)
{
    const struct workspace *work = context;
    if (work->online_progress && work->online_progress->download)
        work->online_progress->download(work->online_progress->archive.context, step, done, total, bytes);
}

static struct cache_io cache_callbacks(struct workspace *work)
{
    return (struct cache_io){work, work->files[INCOMING], cache_valid, cache_publish, cache_discard,
                            cache_space, was_cancelled, cache_progress};
}

static void catalogue_progress(void *context, uint32_t bytes)
{
    cache_progress(context, NULL, 0, 0, bytes);
}

bool check_catalogue(const struct online_progress *progress, struct catalogue *catalogue, struct problem *error)
{
    memset(catalogue, 0, sizeof(*catalogue));
    struct workspace work = {.progress = &progress->archive, .online_progress = progress};
    struct transfer transfer = {&work, was_cancelled, catalogue_progress};
    catalogue_progress(&work, 0);
    bool ok = setup_workspace(&work, error) && check_scratch_space(&work, MANIFEST_LIMIT, error) &&
              download_https(catalogue_url, work.files[INCOMING], MANIFEST_LIMIT, &transfer, error);
    if (ok) {
        uint32_t length;
        BPTR file = Open(work.files[INCOMING], MODE_OLDFILE);
        if (!file || !size_of(file, &length) || !length || length > MANIFEST_LIMIT) {
            ok = problem(error, "The online catalogue is empty, oversized or unreadable.");
        } else {
            char *data = malloc(length);
            if (!data)
                ok = problem(error, "Out of memory reading the online catalogue.");
            else if (Read(file, data, length) != (LONG)length)
                ok = problem(error, "Could not read the online catalogue.");
            else
                ok = parse_catalogue(data, length, catalogue, error);
            free(data);
        }
        if (file)
            Close(file);
    }
    if (!cleanup_workspace(&work) && ok) {
        free_catalogue(catalogue);
        ok = problem(error, "Could not clear the downloaded catalogue from the working drawer.");
    }
    return ok;
}

bool inspect_downloads(const struct catalogue_step *steps, size_t count, const struct offline_progress *progress,
                       struct download_size *size, struct problem *error)
{
    struct workspace work = {.progress = progress};
    bool found;
    bool ok = setup_workspace(&work, error) && open_downloads(false, &found, error);
    if (ok) {
        struct cache_io io = cache_callbacks(&work);
        ok = measure_download(steps, count, &io, size, error);
    }
    if (!cleanup_workspace(&work) && ok)
        ok = problem(error, "Could not clear the cache inspection workspace.");
    return ok;
}

static BPTR lock_operation(bool optional, struct problem *error)
{
    BPTR drawer = Lock(OP_ROOT, ACCESS_READ);
    if (!drawer) {
        LONG code = IoErr();
        if (!optional || (code != ERROR_OBJECT_NOT_FOUND && code != ERROR_DIR_NOT_FOUND))
            problem(error, "Could not read-lock " OP_ROOT " (DOS error %ld).", (long)code);
        return 0;
    }
    /* Check every enclosing drawer before we open packages or remove staging. */
    BPTR system = Lock("SYS:", ACCESS_READ);
    BPTR temp = Lock("SYS:Temp", ACCESS_READ);
    BPTR root = Lock(WORK_ROOT, ACCESS_READ);
    bool ok = system && temp && root;
    if (!ok)
        problem(error, "Could not lock the system-disk parent of " OP_ROOT ".");
    else
        ok = checked_child(system, temp, "Temp", "SYS:Temp", error) &&
             checked_child(temp, root, "BCWBUpdate", WORK_ROOT, error) &&
             checked_child(root, drawer, "Operation", OP_ROOT, error);
    if (root)
        UnLock(root);
    if (temp)
        UnLock(temp);
    if (system)
        UnLock(system);
    if (!ok) {
        UnLock(drawer);
        return 0;
    }
    return drawer;
}

static bool owned_extracted_name(const char *name)
{
    if (!strcmp(name, "PreInstall") || !strcmp(name, "PostInstall"))
        return true;
    if (strncmp(name, "file-", 5))
        return false;
    name += 5;
    size_t digits = strspn(name, "0123456789");
    return digits > 0 && digits <= 10 && !name[digits];
}

static bool cleanup_step_locked(BPTR operation, struct problem *error)
{
    BPTR drawer = Lock(STEP_ROOT, ACCESS_READ);
    if (!drawer)
        return IoErr() == ERROR_OBJECT_NOT_FOUND ||
               problem(error, "Could not open " STEP_ROOT " (DOS error %ld).", (long)IoErr());
    bool ok = checked_child(operation, drawer, "Step", STEP_ROOT, error);
    struct FileInfoBlock info __attribute__((aligned(4)));
    if (ok && !Examine(drawer, &info))
        ok = problem(error, "Could not examine " STEP_ROOT " (DOS error %ld).", (long)IoErr());
    char (*files)[24] = NULL;
    size_t count = 0, capacity = 0;
    while (ok && ExNext(drawer, &info)) {
        const char *name = (const char *)info.fib_FileName;
        if (info.fib_DirEntryType != ST_FILE || !owned_extracted_name(name)) {
            ok = problem(error, "Unexpected entry in " STEP_ROOT ": %s. See " RECOVERY_HELP ".", name);
            break;
        }
        if (count == capacity) {
            size_t larger = capacity ? capacity * 2 : 16;
            void *memory = realloc(files, larger * sizeof(*files));
            if (!memory) {
                ok = problem(error, "Out of memory checking files in " STEP_ROOT ".");
                break;
            }
            files = memory;
            capacity = larger;
        }
        strcpy(files[count++], name);
    }
    if (ok && IoErr() != ERROR_NO_MORE_ENTRIES)
        ok = problem(error, "Could not list " STEP_ROOT " (DOS error %ld).", (long)IoErr());
    UnLock(drawer);
    for (size_t i = 0; ok && i < count; ++i) {
        char path[PATH_CAP];
        snprintf(path, sizeof(path), STEP_ROOT "/%s", files[i]);
        if (!remove_file(path))
            ok = problem(error, "Could not remove %s (DOS error %ld).", path, (long)IoErr());
    }
    free(files);
    if (ok && !remove_file(STEP_ROOT))
        ok = problem(error, "Could not remove " STEP_ROOT " (DOS error %ld).", (long)IoErr());
    return ok;
}

bool clean_step(struct problem *error)
{
    BPTR drawer = lock_operation(false, error);
    if (!drawer)
        return false;
    bool ok = cleanup_step_locked(drawer, error);
    UnLock(drawer);
    return ok;
}

bool clean_operation(size_t count, struct problem *error)
{
    struct problem lookup = {0};
    BPTR drawer = lock_operation(true, &lookup);
    if (!drawer)
        return !lookup.text[0] || problem(error, "%s", lookup.text);
    bool ok = cleanup_step_locked(drawer, error);
    for (size_t i = 0; ok && i < count; ++i) {
        char path[PATH_CAP];
        package_path(path, i);
        if (!remove_file(path))
            ok = problem(error, "Could not clear the retained archive %s (DOS error %ld).", path, (long)IoErr());
    }
    bool marker;
    if (ok)
        ok = checked_file(ONLINE_MARKER, &marker, error) &&
             (!marker || remove_file(ONLINE_MARKER) ||
              problem(error, "Could not clear the online operation marker (DOS error %ld).", (long)IoErr()));
    UnLock(drawer);
    return ok && (remove_file(OP_ROOT) ||
                  problem(error, "Could not clear " OP_ROOT " (DOS error %ld). See " RECOVERY_HELP ".", (long)IoErr()));
}

bool clear_installed_downloads(const struct recovery *record, struct problem *error)
{
    bool marker;
    if (!checked_file(ONLINE_MARKER, &marker, error))
        return false;
    if (!marker)
        return true;
    BPTR operation = lock_operation(false, error);
    if (!operation)
        return false;
    UnLock(operation);
    BPTR file = Open(ONLINE_MARKER, MODE_OLDFILE);
    char contents[sizeof(ONLINE_MAGIC)];
    LONG length = file ? Read(file, contents, sizeof(contents)) : -1;
    if (file)
        Close(file);
    if (length != sizeof(ONLINE_MAGIC) - 1 || memcmp(contents, ONLINE_MAGIC, sizeof(ONLINE_MAGIC) - 1))
        return problem(error, "The online operation marker is invalid. See " RECOVERY_HELP ".");
    bool found;
    if (!open_downloads(false, &found, error))
        return false;
    if (!found)
        return true;
    struct workspace work = {.buffer = malloc(BUFFER_SIZE)};
    if (!work.buffer)
        return problem(error, "Out of memory checking installed downloads.");
    bool ok = true;
    for (size_t i = 0; ok && i < record->count; ++i) {
        const struct identity *identity = &record->steps[i].archive;
        char path[PATH_CAP];
        bool valid;
        cache_path(path, identity);
        ok = cache_valid(&work, path, identity, &valid, error);
        if (ok && valid && !remove_file(path))
            ok = problem(error, "Could not clear the installed download %s (DOS error %ld).", path, (long)IoErr());
    }
    free(work.buffer);
    return ok && flush_system(error);
}

bool prepare_local(const char *path, const char *version, const struct preview *approved, bool backup,
                   const struct offline_progress *progress, struct preview *prepared,
                   struct recovery *record, struct problem *error)
{
    memset(record, 0, sizeof(*record));
    struct workspace work = {.retain_packages = true};
    bool ok = local_archive(path, version, progress, approved, prepared, &work, error);
    if (ok && required_space(&prepared->space, backup) > prepared->space.available)
        ok = problem(error, "Not enough disk space for the approved operation. Return to the preview to review its estimate.");
    if (ok && !prepared->index.pack) {
        package_path(work.retained_path, work.retained++);
        if (!Rename(work.files[OUTER], work.retained_path))
            ok = problem(error, "Could not retain the approved archive (DOS error %ld).", (long)IoErr());
        else if (!SetProtection(work.retained_path, FIBF_WRITE))
            ok = problem(error, "Could not make the retained archive read-only (DOS error %ld).", (long)IoErr());
    }
    if (ok) {
        record->steps = calloc(prepared->count, sizeof(*record->steps));
        if (!record->steps)
            ok = problem(error, "Out of memory preparing the operation record.");
    }
    if (ok) {
        record->count = prepared->count;
        record->backup = backup;
        size_t first = 0;
        if (prepared->index.pack) {
            while (strcmp(prepared->index.steps[first].from, version))
                ++first;
        }
        for (size_t i = 0; i < record->count; ++i) {
            const struct manifest *update = &prepared->updates[i];
            struct step *step = &record->steps[i];
            strcpy(step->from, update->from);
            strcpy(step->to, update->to);
            step->updater = update->updater;
            step->archive = prepared->index.pack ? prepared->index.steps[first + i].archive : prepared->source;
        }
    }
    if (!cleanup_workspace(&work) && ok)
        ok = problem(error, "Could not clear the preparation files in %s.", work.directory);
    if (!ok) {
        free_preview(prepared);
        free(record->steps);
        memset(record, 0, sizeof(*record));
        if (work.made_operation && !clean_operation(work.retained, error))
            return false;
        if (work.made_root)
            DeleteFile(WORK_ROOT);
    }
    return ok;
}

static bool verify_file(struct workspace *work, const char *path, const struct identity *identity, struct problem *error)
{
    BPTR file = Open((STRPTR)path, MODE_OLDFILE);
    if (!file)
        return problem(error, "Could not open %s (DOS error %ld).", path, (long)IoErr());
    bool ok = hash_member(work, file, path, identity, error);
    Close(file);
    return ok;
}

static bool verify_cached_step(void *context, bool nested, const char *name, const struct identity *expected,
                               bool save_step, struct problem *error)
{
    struct workspace *work = context;
    if (!save_step)
        return verify_member(context, nested, name, expected, false, error);
    cache_path(work->cached_path, expected);
    if (strcmp(name, work->cached_path))
        return problem(error, "Invalid selected cache path.");
    if (!work->retain_packages) {
        if (work->cache_lock)
            UnLock(work->cache_lock);
        /* Keep the same cache entry in place while LhA opens it for manifest and member reads. */
        work->cache_lock = Lock((STRPTR)name, ACCESS_READ);
        if (!work->cache_lock)
            return problem(error, "A cached update is unavailable. Choose Download to retrieve it again.");
        bool valid;
        if (!cache_valid(work, name, expected, &valid, error))
            return false;
        if (!valid)
            return problem(error, "A cached update is missing or damaged. Choose Download to retrieve it again.");
        work->nested = work->cached_path;
        return true;
    }

    bool found;
    if (!checked_file(name, &found, error))
        return false;
    if (!found)
        return problem(error, "A cached update is missing. Choose Download to retrieve it again.");
    BPTR input = Open((STRPTR)name, MODE_OLDFILE);
    if (!input)
        return problem(error, "Could not open the cached update.");
    package_path(work->retained_path, work->retained++);
    struct identity actual;
    bool ok = copy_archive(work, input, expected->size, work->retained_path, &actual, error);
    Close(input);
    if (ok && memcmp(actual.digest, expected->digest, sizeof(actual.digest)))
        ok = problem(error, "A cached update changed after preview. Choose Download to verify it again.");
    if (ok && !SetProtection(work->retained_path, FIBF_WRITE))
        ok = problem(error, "Could not make the retained update read-only (DOS error %ld).", (long)IoErr());
    if (ok)
        ok = verify_file(work, work->retained_path, expected, error);
    work->nested = work->retained_path;
    return ok;
}

static bool cached_queue(struct workspace *work, const struct catalogue_step *steps, size_t count,
                         struct preview *preview, struct problem *error)
{
    uint64_t available;
    if (!disk_space("SYS:", &available, &work->block, error))
        return false;
    struct step *selection = calloc(count, sizeof(*selection));
    if (!selection)
        return problem(error, "Out of memory preparing the online queue.");
    for (size_t i = 0; i < count; ++i) {
        char path[PATH_CAP];
        selection[i] = steps[i].step;
        cache_path(path, &selection[i].archive);
        size_t length = strlen(path) + 1;
        if (length > sizeof(selection[i].member)) {
            free(selection);
            return problem(error, "The cache path is too long for the update queue.");
        }
        memcpy(selection[i].member, path, length);
    }
    struct preview_io io = {work, load_manifest, verify_cached_step, installed_info, was_cancelled};
    bool ok = build_indexed_preview(selection, count, available, work->block, &io, preview, error);
    free(selection);
    return ok;
}

bool preview_online(const struct catalogue_step *steps, size_t count, const struct online_progress *progress,
                    struct preview *preview, struct problem *error)
{
    memset(preview, 0, sizeof(*preview));
    struct workspace work = {.progress = &progress->archive, .online_progress = progress};
    bool found;
    bool ok = setup_workspace(&work, error) && open_downloads(true, &found, error);
    if (ok) {
        struct cache_io io = cache_callbacks(&work);
        ok = download_updates(steps, count, &io, error) && cached_queue(&work, steps, count, preview, error);
    }
    if (!cleanup_workspace(&work) && ok) {
        free_preview(preview);
        ok = problem(error, "Could not clear the download workspace.");
    }
    return ok;
}

bool prepare_online(const struct catalogue_step *steps, size_t count, bool backup,
                    const struct offline_progress *progress, struct preview *prepared,
                    struct recovery *record, struct problem *error)
{
    memset(prepared, 0, sizeof(*prepared));
    memset(record, 0, sizeof(*record));
    struct workspace work = {.progress = progress, .retain_packages = true};
    bool found;
    bool ok = setup_workspace(&work, error) && open_downloads(false, &found, error);
    if (ok && !found)
        ok = problem(error, "The download cache is missing. Choose Download before installing.");
    if (ok)
        ok = create_operation(&work, true, error) && cached_queue(&work, steps, count, prepared, error);
    if (ok && required_space(&prepared->space, backup) > prepared->space.available)
        ok = problem(error, "Not enough disk space for the approved operation. Return to the preview to review its estimate.");
    if (ok) {
        record->steps = calloc(count, sizeof(*record->steps));
        if (!record->steps) {
            ok = problem(error, "Out of memory preparing the operation record.");
        } else {
            record->count = count;
            record->backup = backup;
            for (size_t i = 0; i < count; ++i)
                record->steps[i] = steps[i].step;
        }
    }
    if (!cleanup_workspace(&work) && ok)
        ok = problem(error, "Could not clear the preparation files in %s.", work.directory);
    if (!ok) {
        free_preview(prepared);
        free(record->steps);
        memset(record, 0, sizeof(*record));
        if (work.made_operation && !clean_operation(work.retained, error))
            return false;
        if (work.made_root)
            DeleteFile(WORK_ROOT);
    }
    return ok;
}

bool recheck_extracted(const char *path, const struct identity *expected,
                       const struct offline_progress *progress, struct problem *error)
{
    struct workspace work = {.progress = progress, .buffer = malloc(BUFFER_SIZE)};
    if (!work.buffer)
        return problem(error, "Out of memory checking the extracted file.");
    bool ok = verify_file(&work, path, expected, error);
    free(work.buffer);
    return ok;
}

static bool read_retained(struct workspace *work, const struct recovery *record, size_t index,
                          struct manifest *manifest, struct problem *error)
{
    const struct step *step = &record->steps[index];
    if (step->updater && index + 1 != record->count)
        return problem(error, "BCWBUpdate can only be replaced in the final step of this operation.");
    package_path(work->retained_path, index);
    work->outer = work->retained_path;
    status(work, work->retained_path);
    if (!verify_file(work, work->outer, &step->archive, error))
        return false;
    size_t length;
    char *data = load_manifest(work, false, &length, error);
    if (!data)
        return false;
    bool ok = parse_manifest(data, length, manifest, error);
    free(data);
    if (ok && (manifest->pack || strcmp(manifest->from, step->from) ||
               strcmp(manifest->to, step->to) || manifest->updater != step->updater))
        ok = problem(error, "Verified archive does not match the recorded step %s to %s.", step->from, step->to);
    return ok;
}

static bool prepare_retained_workspace(struct workspace *work, struct problem *error)
{
    BPTR drawer = lock_operation(false, error);
    if (!drawer)
        return false;
    UnLock(drawer);
    uint64_t available;
    return disk_space("SYS:", &available, &work->block, error) && setup_workspace(work, error);
}

bool retained_final_manifest(const struct recovery *record, struct manifest *manifest, struct problem *error)
{
    memset(manifest, 0, sizeof(*manifest));
    struct workspace work = {0};
    bool ok = prepare_retained_workspace(&work, error) &&
              read_retained(&work, record, record->count - 1, manifest, error);
    if (!cleanup_workspace(&work) && ok)
        ok = problem(error, "Could not clear the final verification files in %s.", work.directory);
    if (!ok)
        free_manifest(manifest);
    return ok;
}

bool recheck_packages(const struct recovery *record, const struct offline_progress *progress, struct problem *error)
{
    if (record->current == record->count)
        return true;
    struct workspace work = {.progress = progress};
    bool ok = prepare_retained_workspace(&work, error);
    for (size_t i = record->current; ok && i < record->count; ++i) {
        struct manifest update = {0};
        ok = read_retained(&work, record, i, &update, error);
        for (size_t j = 0; ok && j < update.operation_count; ++j) {
            const struct operation *op = &update.operations[j];
            if (op->directory || op->action == REMOVE_FILE)
                continue;
            char member[PATH_CAP + sizeof("Files/")];
            snprintf(member, sizeof(member), "Files/%s", op->path);
            ok = verify_member(&work, false, member, &op->file, false, error);
        }
        for (size_t j = 0; ok && j < update.hook_count; ++j)
            ok = verify_member(&work, false, update.hooks[j].path, &update.hooks[j].file, false, error);
        free_manifest(&update);
    }
    if (!cleanup_workspace(&work) && ok)
        ok = problem(error, "Could not clear the verification files in %s.", work.directory);
    return ok;
}

void extracted_path(char path[PATH_CAP], size_t position)
{
    snprintf(path, PATH_CAP, STEP_ROOT "/file-%lu", (unsigned long)position);
}

static bool extract_verified(struct workspace *work, const char *member, const char *output,
                             const struct identity *identity, struct problem *error)
{
    return check_scratch_space(work, identity->size, error) &&
           extract(work, false, member, output, error) && verify_file(work, output, identity, error);
}

bool extract_step(const struct recovery *record, const struct offline_progress *progress,
                  struct manifest *manifest, struct problem *error)
{
    memset(manifest, 0, sizeof(*manifest));
    struct workspace work = {.progress = progress};
    bool ok = prepare_retained_workspace(&work, error) &&
              read_retained(&work, record, record->current, manifest, error) && clean_step(error);
    if (ok) {
        BPTR drawer = CreateDir(STEP_ROOT);
        if (drawer)
            UnLock(drawer);
        else
            ok = problem(error, "Could not create the step drawer (DOS error %ld).", (long)IoErr());
    }
    for (size_t i = 0; ok && i < manifest->operation_count; ++i) {
        const struct operation *op = &manifest->operations[i];
        if (op->directory || op->action == REMOVE_FILE)
            continue;
        char member[PATH_CAP + sizeof("Files/")], output[PATH_CAP];
        snprintf(member, sizeof(member), "Files/%s", op->path);
        extracted_path(output, i);
        ok = extract_verified(&work, member, output, &op->file, error);
    }
    for (size_t i = 0; ok && i < manifest->hook_count; ++i) {
        const struct hook *hook = &manifest->hooks[i];
        char output[PATH_CAP];
        snprintf(output, sizeof(output), STEP_ROOT "/%s", hook->path);
        ok = extract_verified(&work, hook->path, output, &hook->file, error);
    }
    if (!cleanup_workspace(&work) && ok)
        ok = problem(error, "Could not clear the extraction files in %s.", work.directory);
    if (!ok)
        free_manifest(manifest);
    return ok;
}

bool execute_hook(const struct hook *hook, const struct offline_progress *progress, struct problem *error)
{
    char path[PATH_CAP], command[PATH_CAP + 16];
    snprintf(path, sizeof(path), STEP_ROOT "/%s", hook->path);
    if (!recheck_extracted(path, &hook->file, progress, error))
        return false;
    snprintf(command, sizeof(command), "C:Execute \"%s\"", path);
    LONG code = -1;
    if (!run_archive_process(progress, command, UPDATE_LOG, true, &code, error))
        return false;
    return code == 0 || problem(error, "%s failed (return code %ld). See " UPDATE_LOG ".", hook->path, (long)code);
}
