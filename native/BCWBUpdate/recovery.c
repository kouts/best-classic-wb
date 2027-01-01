#include "recovery.h"
#include "vendor/wjcryptlib/WjCryptLib_Sha256.h"

#include <dos/dos.h>
#include <dos/dosextens.h>
#include <proto/dos.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define VERSION "SYS:S/BCWB-Version"
#define STATE "SYS:System/BCWBUpdate.state"
#define GUIDE " See " RECOVERY_HELP "."
#define MAGIC "BCWBstate1"

/* Close hands data to the filesystem. Checkpoint the volume as well so
   an immediate reboot cannot leave a later rename ahead of the data. */
bool flush_system(struct problem *error)
{
    struct MsgPort *handler = DeviceProc("SYS:");
    return (handler && DoPkt(handler, ACTION_FLUSH, 0, 0, 0, 0, 0)) ||
           problem(error, "Could not flush the system disk (DOS error %ld)." GUIDE, (long)IoErr());
}

void package_path(char path[PATH_CAP], size_t step_index)
{
    snprintf(path, PATH_CAP, OP_ROOT "/%lu.lha", (unsigned long)step_index);
}

static bool exists(const char *path, bool *found, struct problem *error)
{
    BPTR lock = Lock((STRPTR)path, ACCESS_READ);
    *found = lock != 0;
    if (lock)
        UnLock(lock);
    else if (IoErr() != ERROR_OBJECT_NOT_FOUND)
        return problem(error, "Cannot check %s (DOS error %ld)." GUIDE, path, (long)IoErr());
    return true;
}

static bool discard(const char *path, struct problem *error)
{
    return DeleteFile((STRPTR)path) || IoErr() == ERROR_OBJECT_NOT_FOUND ||
           problem(error, "Cannot clear %s (DOS error %ld)." GUIDE, path, (long)IoErr());
}

struct paths { const char *current, *staged, *prior; };
static const struct paths state = {STATE, STATE ".new", STATE ".old"};
static const struct paths version_file = {VERSION, VERSION ".new", VERSION ".old"};

/* A closed staging file is committed by the second rename. Until then the
   previous record is authoritative, even if power failed between renames. */
static bool replace(const struct paths *paths, bool previous, struct problem *error)
{
    if (!flush_system(error))
        return false;
    if (previous && !Rename((STRPTR)paths->current, (STRPTR)paths->prior))
        return problem(error, "Cannot preserve %s (DOS error %ld)." GUIDE, paths->current, (long)IoErr());
    if (!Rename((STRPTR)paths->staged, (STRPTR)paths->current)) {
        LONG code = IoErr();
        if (previous)
            Rename((STRPTR)paths->prior, (STRPTR)paths->current);
        return problem(error, "Cannot commit %s (DOS error %ld)." GUIDE, paths->current, (long)code);
    }
    return flush_system(error) && (!previous || (discard(paths->prior, error) && flush_system(error)));
}

static bool recover_file(const struct paths *paths, bool *present, struct problem *error)
{
    bool prior;
    if (!exists(paths->current, present, error) || !exists(paths->prior, &prior, error))
        return false;
    if (!*present && prior) {
        if (!Rename((STRPTR)paths->prior, (STRPTR)paths->current))
            return problem(error, "Cannot restore %s." GUIDE, paths->current);
        *present = true;
    }
    return true;
}

static bool read_version(char version[VERSION_CAP], struct problem *error)
{
    BPTR file = Open(VERSION, MODE_OLDFILE);
    if (!file)
        return problem(error, "No readable " VERSION ". A supported BCWB installation is required." GUIDE);
    char data[VERSION_CAP + 1];
    LONG length = Read(file, data, sizeof(data));
    Close(file);
    return (length > 0 && installed_version(version, data, (size_t)length)) ||
           problem(error, VERSION " must contain one stable release version followed by LF." GUIDE);
}

/* Versioned, fixed-width fields, independent of CPU byte order and C padding.
   Hash the complete record so a short or mixed write cannot direct a retry. */
enum { HEADER = sizeof(MAGIC) - 1 + 5, ITEM = 2 * VERSION_CAP + 37, MAX_STEPS = 8192 };

static bool transfer(BPTR file, bool writing, void *data, LONG length, Sha256Context *sha)
{
    LONG done = writing ? Write(file, data, length) : Read(file, data, length);
    if (done != length)
        return false;
    Sha256Update(sha, data, length);
    return true;
}

static bool valid_step(const struct recovery *r, size_t i)
{
    const struct step *s = &r->steps[i];
    return valid_version(s->from) && valid_version(s->to) && version_order(s->from, s->to) < 0 &&
           (!i || !strcmp(r->steps[i-1].to, s->from)) && (!s->updater || i+1 == r->count) &&
           s->archive.size && s->archive.size <= MEMBER_LIMIT;
}

static bool transfer_record(BPTR file, bool writing, struct recovery *r)
{
    Sha256Context sha;
    Sha256Initialise(&sha);
    uint8_t header[HEADER] = MAGIC;
    uint8_t *fields = header + sizeof(MAGIC) - 1;
    if (writing) {
        if (!r->count || r->count > MAX_STEPS || r->current >= r->count || !r->steps)
            return false;
        fields[0] = r->backup;
        fields[1] = r->count >> 8;
        fields[2] = r->count;
        fields[3] = r->current >> 8;
        fields[4] = r->current;
    }
    if (!transfer(file, writing, header, sizeof(header), &sha))
        return false;
    if (!writing) {
        if (memcmp(header, MAGIC, sizeof(MAGIC)-1) || fields[0] > 1)
            return false;
        r->backup = fields[0];
        r->count = fields[1] * 256u + fields[2];
        r->current = fields[3] * 256u + fields[4];
        if (!r->count || r->count > MAX_STEPS || r->current >= r->count)
            return false;
        r->steps = calloc(r->count, sizeof(*r->steps));
        if (!r->steps)
            return false;
    }
    for (size_t i = 0; i < r->count; ++i) {
        struct step *s = &r->steps[i];
        uint8_t row[ITEM] = {0};
        uint8_t *p = row + 2 * VERSION_CAP;
        if (writing) {
            if (!valid_step(r, i))
                return false;
            memcpy(row, s->from, strlen(s->from));
            memcpy(row + VERSION_CAP, s->to, strlen(s->to));
            p[0] = s->updater;
            for (unsigned j = 0; j < 4; ++j)
                p[j+1] = s->archive.size >> (24 - 8*j);
            memcpy(p+5, s->archive.digest, 32);
        }
        if (!transfer(file, writing, row, sizeof(row), &sha))
            return false;
        if (!writing) {
            if (row[VERSION_CAP-1] || row[2*VERSION_CAP-1] || p[0] > 1)
                return false;
            memcpy(s->from, row, VERSION_CAP);
            memcpy(s->to, row + VERSION_CAP, VERSION_CAP);
            s->updater = p[0];
            for (unsigned j = 0; j < 4; ++j)
                s->archive.size = (s->archive.size << 8) | p[j+1];
            memcpy(s->archive.digest, p+5, 32);
            if (!valid_step(r, i))
                return false;
        }
    }
    SHA256_HASH hash;
    Sha256Finalise(&sha, &hash);
    if (writing)
        return Write(file, hash.bytes, 32) == 32;
    uint8_t saved[33];
    return Read(file, saved, sizeof(saved)) == 32 && !memcmp(saved, hash.bytes, 32);
}

bool save_recovery(const struct recovery *record, struct problem *error)
{
    struct recovery copy = *record;
    bool previous;
    if (!exists(STATE, &previous, error))
        return false;
    if (previous != (record->current != 0))
        return problem(error, "Unexpected operation record. Refusing to replace it." GUIDE);
    BPTR file = Open(STATE ".new", MODE_NEWFILE);
    if (!file)
        return problem(error, "Cannot create " STATE ".new (DOS error %ld).", (long)IoErr());
    bool ok = transfer_record(file, true, &copy);
    if (!Close(file) || !ok) {
        DeleteFile(STATE ".new");
        return problem(error, "Failed to write the operation record. Check free disk space." GUIDE);
    }
    return replace(&state, previous, error);
}

bool load_recovery(struct recovery *record, char version[VERSION_CAP], struct problem *error)
{
    memset(record, 0, sizeof(*record));
    bool present;
    if (!recover_file(&state, &present, error))
        return false;
    if (!present) {
        const char *files[] = {state.staged, version_file.prior, version_file.staged};
        for (size_t i = 0; i < sizeof(files)/sizeof(*files); ++i) {
            bool leftover;
            if (!exists(files[i], &leftover, error))
                return false;
            if (leftover)
                return problem(error, "%s exists without an operation record." GUIDE, files[i]);
        }
        return read_version(version, error);
    }
    BPTR file = Open(STATE, MODE_OLDFILE);
    bool ok = file && transfer_record(file, false, record);
    if (file)
        Close(file);
    if (!ok) {
        problem(error, "Cannot verify the interrupted operation record." GUIDE);
        goto failed;
    }
    if (!recover_file(&version_file, &present, error) || !read_version(version, error))
        goto failed;
    const struct step *step = &record->steps[record->current];
    bool advanced = !strcmp(version, step->to);
    if (advanced)
        ++record->current;
    else if (strcmp(version, step->from)) {
        problem(error, "BCWB %s does not match the recorded step %s to %s." GUIDE,
                version, step->from, step->to);
        goto failed;
    }
    if (!discard(state.prior, error) || !discard(state.staged, error) ||
        !discard(version_file.prior, error) || !discard(version_file.staged, error))
        goto failed;
    if (advanced && record->current < record->count && !save_recovery(record, error))
        goto failed;
    return true;
failed:
    free(record->steps);
    memset(record, 0, sizeof(*record));
    return false;
}

bool complete_step(struct recovery *record, struct problem *error)
{
    if (record->current >= record->count)
        return problem(error, "No step is in progress." GUIDE);
    const struct step *step = &record->steps[record->current];
    char version[VERSION_CAP];
    if (!read_version(version, error))
        return false;
    if (strcmp(version, step->from))
        return problem(error, "The installed version changed during the update." GUIDE);
    char data[VERSION_CAP+1];
    LONG size = snprintf(data, sizeof(data), "%s\n", step->to);
    BPTR file = Open(VERSION ".new", MODE_NEWFILE);
    if (!file)
        return problem(error, "Cannot open " VERSION ".new (DOS error %ld)." GUIDE, (long)IoErr());
    bool ok = Write(file, data, size) == size;
    if (!Close(file) || !ok || !SetProtection(VERSION ".new", 2)) {
        DeleteFile(VERSION ".new");
        return problem(error, "Cannot write the next BCWB version." GUIDE);
    }
    if (!replace(&version_file, true, error))
        return false;
    ++record->current;
    return record->current == record->count || save_recovery(record, error);
}

bool clear_recovery(struct problem *error)
{
    return flush_system(error) && discard(state.prior, error) && discard(state.staged, error) &&
           discard(STATE, error) && flush_system(error);
}
