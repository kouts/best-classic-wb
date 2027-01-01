#ifndef BCWB_TEST_DOS_H
#define BCWB_TEST_DOS_H
/* Minimal DOS surface for the host-only recovery tests. */
#include <stdint.h>
typedef struct file *BPTR;
typedef int32_t LONG;
typedef char *STRPTR;
enum { ACCESS_READ, MODE_OLDFILE, MODE_NEWFILE, ERROR_OBJECT_NOT_FOUND };
#endif
