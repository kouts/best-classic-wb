#include <proto/dos.h>
#include <dos/dosextens.h>
#include "recovery.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define VERSION "SYS:S/BCWB-Version"
#define STATE "SYS:System/BCWBUpdate.state"

struct file {
    char name[80];
    unsigned char data[1024];
    LONG size, pos;
};
static struct file disk[10];
static int fail_rename, fail_write;
static int fail_flush;
static struct MsgPort volume;

struct MsgPort *DeviceProc(STRPTR path) { assert(!strcmp(path,"SYS:")); return &volume; }
LONG DoPkt(struct MsgPort *port, LONG action, LONG a, LONG b, LONG c, LONG d, LONG e)
{
    assert(port == &volume && action == ACTION_FLUSH && !(a || b || c || d || e));
    return !fail_flush || --fail_flush;
}

BPTR Lock(STRPTR path, LONG mode)
{
    assert(mode == ACCESS_READ);
    for (size_t i = 0; i < sizeof(disk)/sizeof(*disk); ++i)
        if (!strcmp(path, disk[i].name))
            return &disk[i];
    return NULL;
}
void UnLock(BPTR lock) { assert(lock); }
LONG IoErr(void) { return ERROR_OBJECT_NOT_FOUND; }
LONG DeleteFile(STRPTR path)
{
    BPTR f = Lock(path, ACCESS_READ);
    if (f)
        *f = (struct file){0};
    return f != NULL;
}
BPTR Open(STRPTR path, LONG mode)
{
    BPTR f = Lock(path, ACCESS_READ);
    if (mode == MODE_NEWFILE) {
        if (!f)
            f = Lock("", ACCESS_READ);
        assert(f && strlen(path) < sizeof(f->name));
        strcpy(f->name, path);
        f->size = 0;
    }
    if (f)
        f->pos = 0;
    return f;
}
LONG Read(BPTR f, void *data, LONG n)
{
    if (n > f->size - f->pos)
        n = f->size - f->pos;
    memcpy(data, f->data + f->pos, n);
    f->pos += n;
    return n;
}
LONG Write(BPTR f, void *data, LONG n)
{
    if (fail_write && !--fail_write)
        return -1;
    assert(f->size + n <= (LONG)sizeof(f->data));
    memcpy(f->data + f->size, data, n);
    f->size += n;
    return n;
}
LONG Close(BPTR f) { assert(f); return 1; }
LONG Rename(STRPTR path, STRPTR dest)
{
    BPTR f = Lock(path, ACCESS_READ);
    if (!f || Lock(dest, ACCESS_READ) || (fail_rename && !--fail_rename))
        return 0;
    strcpy(f->name, dest);
    return 1;
}
LONG SetProtection(STRPTR path, LONG mask) { return mask == 2 && Lock(path, ACCESS_READ); }

static struct problem err;
static struct step steps[] = {
    {.from="90.0.0", .to="90.0.1", .archive={.size=0x1000200, .digest={0x12,0x32}}},
    {.from="90.0.1", .to="90.0.2", .archive={.size=17, .digest={0x17}}}
};

static void version(char *data)
{
    BPTR f = Open(VERSION, MODE_NEWFILE);
    assert(Write(f, data, 7) == 7);
    Close(f);
}

static struct recovery start(void)
{
    memset(disk, 0, sizeof(disk));
    version("90.0.0\n");
    struct recovery r = {steps, 2, 0, true};
    assert(save_recovery(&r, &err));
    return r;
}

static struct recovery resume(size_t index)
{
    struct recovery r;
    char v[VERSION_CAP];
    assert(load_recovery(&r, v, &err));
    assert(r.count == 2 && r.current == index && r.backup);
    assert(!strcmp(v, index ? steps[index-1].to : steps[0].from));
    assert(r.steps[0].archive.size == steps[0].archive.size && r.steps[1].archive.digest[0] == 0x17);
    return r;
}

int main(void)
{
    char v[VERSION_CAP];
    struct recovery r;
    assert(!load_recovery(&r, v, &err));
    r = start();
    assert(!save_recovery(&r, &err));
    assert(complete_step(&r, &err));
    r = resume(1);
    assert(complete_step(&r, &err));
    free(r.steps);
    r = resume(2);
    assert(!complete_step(&r, &err));
    assert(clear_recovery(&err));
    free(r.steps);
    assert(load_recovery(&r, v, &err) && !r.count && !strcmp(v,"90.0.2"));
    Open(VERSION ".new", MODE_NEWFILE);
    assert(!load_recovery(&r, v, &err));
    assert(Lock(VERSION ".new", ACCESS_READ));

    r = start();
    assert(clear_recovery(&err));
    r.backup = false;
    assert(save_recovery(&r, &err));
    assert(load_recovery(&r, v, &err) && !r.backup && r.count == 2);
    free(r.steps);

    for (int i = 1; i <= 4; ++i) {
        r = start();
        fail_rename = i;
        assert(!complete_step(&r, &err));
        r = resume(i <= 2 ? 0 : 1);
        assert(complete_step(&r, &err));
        free(r.steps);
    }
    for (int i = 1; i <= 5; ++i) {
        r = start();
        fail_write = i;
        assert(!complete_step(&r, &err));
        r = resume(i == 1 ? 0 : 1);
        free(r.steps);
    }
    for (int i = 1; i <= 6; ++i) {
        r = start();
        fail_flush = i;
        assert(!complete_step(&r, &err));
        r = resume(i == 1 ? 0 : 1);
        free(r.steps);
    }
    start();
    assert(Rename(VERSION, VERSION ".old"));
    r = resume(0);
    free(r.steps);
    version("90.0.1\n");
    assert(Rename(STATE, STATE ".old"));
    r = resume(1);
    free(r.steps);
    version("95.0.1\n");
    assert(!load_recovery(&r, v, &err));
    start();
    Lock(STATE, ACCESS_READ)->data[16] ^= 1;
    assert(!load_recovery(&r, v, &err));
    start();
    --Lock(STATE, ACCESS_READ)->size;
    assert(!load_recovery(&r, v, &err));
    puts("Interrupted renames, failed writes, corrupt records and step reconciliation passed.");
}
