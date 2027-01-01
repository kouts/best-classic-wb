#include "recovery.h"
#include "vendor/wjcryptlib/WjCryptLib_Sha256.h"

#include <dos/dos.h>
#include <dos/dosextens.h>
#include <proto/dos.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define PARENT "SYS:Backups"
#define CURRENT PARENT "/BCWBUpdate"
#define STAGE CURRENT "-New"
#define OLD CURRENT "-Old"
#define CONTENTS "/Files"
#define LIST "/Paths"
#define START "/BCWB-Version"
#define MARKER "/Complete"
#define SIGN "BCWBUpdate backup 1\n"
enum { CAP = PATH_CAP + sizeof(STAGE CONTENTS "/"), BUFFER = 16384 };

static bool fail(struct problem *error, const char *path)
{
    return problem(error, "Backup failed at %s (DOS error %ld). Check the file and available disk space.",
                   path, (long)IoErr());
}

static int order(const void *a, const void *b)
{
    return path_order(*(const char *const *)a, *(const char *const *)b);
}

static bool missing(void)
{
    LONG code = IoErr();
    return code == ERROR_OBJECT_NOT_FOUND || code == ERROR_DIR_NOT_FOUND;
}

/* Return 0 for an absent object, 1 for a file and 2 for a drawer. Never
   follow a link outside the expected path when collecting or retiring data. */
static int inspect(const char *path, struct FileInfoBlock *info)
{
    BPTR lock = Lock((STRPTR)path, ACCESS_READ);
    if (!lock)
        return missing() ? 0 : -1;
    BPTR sys = Lock("SYS:", ACCESS_READ);
    char actual[CAP+64], expected[CAP+64];
    bool ok = sys && NameFromLock(sys, expected, sizeof(expected)) &&
              AddPart(expected, (STRPTR)path+4, sizeof(expected)) &&
              NameFromLock(lock, actual, sizeof(actual)) && !path_order(actual, expected) &&
              Examine(lock, info);
    if (sys)
        UnLock(sys);
    UnLock(lock);
    if (ok && info->fib_DirEntryType == ST_USERDIR)
        return 2;
    if (ok && info->fib_DirEntryType == ST_FILE && info->fib_Size >= 0)
        return 1;
    SetIoErr(ERROR_OBJECT_WRONG_TYPE);
    return -1;
}

static bool make_drawer(const char *path)
{
    BPTR dir = CreateDir((STRPTR)path);
    if (!dir)
        return false;
    UnLock(dir);
    return true;
}

static bool make_parents(char *dest)
{
    for (char *p = dest + sizeof(STAGE CONTENTS); *p; ++p) {
        if (*p != '/')
            continue;
        *p = 0;
        bool ok = make_drawer(dest) || IoErr() == ERROR_OBJECT_EXISTS;
        *p = '/';
        if (!ok)
            return false;
    }
    return true;
}

static bool write_text(const char *path, const char *data)
{
    BPTR file = Open((STRPTR)path, MODE_NEWFILE);
    if (!file)
        return false;
    LONG size = strlen(data);
    bool ok = Write(file, (APTR)data, size) == size;
    return Close(file) && ok;
}

static bool marked(const char *root)
{
    char path[CAP], data[sizeof(SIGN)];
    snprintf(path, sizeof(path), "%s" MARKER, root);
    BPTR file = Open(path, MODE_OLDFILE);
    if (!file)
        return false;
    LONG length = Read(file, data, sizeof(data));
    Close(file);
    return length == sizeof(SIGN)-1 && !memcmp(data, SIGN, sizeof(SIGN)-1);
}

static bool copy_contents(BPTR src, BPTR dest, LONG size, unsigned char *buffer, SHA256_HASH *hash)
{
    Sha256Context sha;
    Sha256Initialise(&sha);
    while (size) {
        LONG n = Read(src, buffer, size < BUFFER ? size : BUFFER);
        if (n <= 0 || (dest && Write(dest, buffer, n) != n))
            return false;
        Sha256Update(&sha, buffer, n);
        size -= n;
    }
    Sha256Finalise(&sha, hash);
    return Read(src, buffer, 1) == 0;
}

static bool copy_original(char *source, char *dest, LONG size, unsigned char *buffer)
{
    BPTR input = Open(source, MODE_OLDFILE);
    if (!input)
        return false;
    BPTR output = Open(dest, MODE_NEWFILE);
    SHA256_HASH before, after;
    bool ok = output && copy_contents(input, output, size, buffer, &before);
    Close(input);
    if (!output || !Close(output) || !ok)
        return false;
    input = Open(dest, MODE_OLDFILE);
    if (!input)
        return false;
    ok = copy_contents(input, 0, size, buffer, &after);
    Close(input);
    return ok && !memcmp(before.bytes, after.bytes, sizeof(before.bytes));
}

static bool save_one(const char *relative, BPTR list, unsigned char *buffer, struct problem *error)
{
    char source[CAP], dest[CAP];
    snprintf(source, sizeof(source), "SYS:%s", relative);
    snprintf(dest, sizeof(dest), STAGE CONTENTS "/%s", relative);
    struct FileInfoBlock info __attribute__((aligned(4)));
    int type = inspect(source, &info);
    if (type < 0)
        return fail(error, source);
    if (type) {
        if (!make_parents(dest))
            return fail(error, dest);
        if (type == 2) {
            if (!make_drawer(dest))
                return fail(error, dest);
        } else if (!copy_original(source, dest, info.fib_Size, buffer)) {
            return fail(error, source);
        }
        if (!SetComment(dest, info.fib_Comment) || !SetProtection(dest, info.fib_Protection))
            return fail(error, dest);
    }
    /* The literal original path follows a fixed two-byte prefix. Metadata
       lives on the corresponding backed-up object, including empty drawers. */
    char line[PATH_CAP+4];
    LONG len = snprintf(line, sizeof(line), "%c %s\n", "-FD"[type], relative);
    return Write(list, line, len) == len || fail(error, STAGE LIST);
}

static void remove_member(const char *root, const char *path)
{
    char dest[CAP];
    snprintf(dest, sizeof(dest), "%s" CONTENTS "/%s", root, path);
    struct FileInfoBlock info __attribute__((aligned(4)));
    if (inspect(dest, &info) > 0) {
        SetProtection(dest, 0);
        DeleteFile(dest);
    }
    /* Only empty, implicit parent drawers can be removed this way. */
    char *slash;
    while ((slash = strrchr(dest, '/')) && slash > dest + strlen(root) + strlen(CONTENTS)) {
        *slash = 0;
        if (!DeleteFile(dest))
            break;
    }
}

static bool clear_structure(const char *root)
{
    const char *const names[] = {CONTENTS, LIST, START, MARKER, ""};
    char path[CAP];
    for (unsigned i = 0; i < sizeof(names)/sizeof(*names); ++i) {
        snprintf(path, sizeof(path), "%s%s", root, names[i]);
        if (!DeleteFile(path) && !missing())
            return false;
    }
    return true;
}

static bool retire_previous(void)
{
    /* Only delete named backup members. Leave unlisted user files intact. */
    if (!marked(OLD))
        return false;
    BPTR list = Open(OLD LIST, MODE_OLDFILE);
    if (!list)
        return false;
    char line[PATH_CAP+4];
    bool ok = true;
    SetIoErr(0);
    while (FGets(list, line, sizeof(line))) {
        size_t length = strlen(line);
        if (length < 4 || line[length-1] != '\n' || line[1] != ' ' || !strchr("FD-", line[0])) {
            ok = false;
            break;
        }
        line[length-1] = 0;
        if (!valid_path(line+2)) {
            ok = false;
            break;
        }
        if (line[0] != '-')
            remove_member(OLD, line+2);
        SetIoErr(0);
    }
    ok = ok && !IoErr();
    Close(list);
    return ok && clear_structure(OLD);
}

static bool replace_backup(const char **paths, size_t count, const char *version,
                           unsigned char *buffer, void (*status)(void *,const char *),
                           void *context, struct problem *error)
{
    struct FileInfoBlock info __attribute__((aligned(4)));
    int parent = inspect(PARENT, &info);
    if (parent != 2 && (parent != 0 || !make_drawer(PARENT)))
        return fail(error, PARENT);
    int prior = inspect(CURRENT, &info);
    if ((prior && (prior != 2 || !marked(CURRENT))) || inspect(OLD, &info) || inspect(STAGE, &info))
        return problem(error, "Review the existing backup drawers before continuing. See " RECOVERY_HELP ".");
    if (!make_drawer(STAGE))
        return fail(error, STAGE);

    bool ok = false;
    BPTR list = make_drawer(STAGE CONTENTS) ? Open(STAGE LIST, MODE_NEWFILE) : 0;
    if (!list) {
        fail(error, STAGE);
        goto failed;
    }
    ok = true;
    for (size_t i = 0; i < count && ok; ++i) {
        if (status)
            status(context, paths[i]);
        ok = save_one(paths[i], list, buffer, error);
    }
    if (!Close(list) && ok)
        ok = fail(error, STAGE LIST);
    if (!ok)
        goto failed;
    char start[VERSION_CAP+1];
    snprintf(start, sizeof(start), "%s\n", version);
    if (!write_text(STAGE START, start) || !SetProtection(STAGE START, 2) ||
        !write_text(STAGE MARKER, SIGN) || !marked(STAGE)) {
        fail(error, STAGE);
        goto failed;
    }
    if (!flush_system(error))
        goto failed;
    if (prior && !Rename(CURRENT, OLD)) {
        fail(error, CURRENT);
        goto failed;
    }
    if (!Rename(STAGE, CURRENT)) {
        fail(error, STAGE);
        if (prior && !Rename(OLD, CURRENT))
            return problem(error, "Previous backup preserved in " OLD ". See " RECOVERY_HELP ".");
        goto failed;
    }
    if (!flush_system(error))
        return false;
    if (prior && !retire_previous())
        return problem(error, "Backup complete, but " OLD " could not be retired. See " RECOVERY_HELP ".");
    return !prior || flush_system(error);

failed:
    for (size_t i = count; i; --i)
        remove_member(STAGE, paths[i-1]);
    clear_structure(STAGE);
    return false;
}

bool prepare_backup(const struct preview *preview, void (*status)(void *,const char *),
                    void *context, struct problem *error)
{
    size_t count = 0;
    for (size_t i = 0; i < preview->count; ++i)
        count += preview->updates[i].operation_count;
    const char **paths = malloc((count ? count : 1) * sizeof(*paths));
    unsigned char *buffer = malloc(BUFFER);
    if (!paths || !buffer) {
        free(paths);
        free(buffer);
        return problem(error, "Not enough memory to prepare the backup.");
    }
    size_t n = 0;
    for (size_t i = 0; i < preview->count; ++i) {
        const struct manifest *m = &preview->updates[i];
        for (size_t j = 0; j < m->operation_count; ++j)
            paths[n++] = m->operations[j].path;
    }
    qsort(paths, count, sizeof(*paths), order);
    size_t unique = 0;
    for (size_t i = 0; i < count; ++i)
        if (!unique || path_order(paths[i], paths[unique-1]))
            paths[unique++] = paths[i];
    bool ok = replace_backup(paths, unique, preview->updates[0].from, buffer, status, context, error);
    free(paths);
    free(buffer);
    return ok;
}
