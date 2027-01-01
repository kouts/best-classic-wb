#ifndef BCWB_DOWNLOAD_H
#define BCWB_DOWNLOAD_H

#include "preview.h"

struct transfer {
    void *context;
    bool (*cancelled)(void *context);
    void (*progress)(void *context, uint32_t bytes);
};

/* The caller supplies an unused temporary file path, then verifies the result. */
bool download_https(const char *url, const char *path, uint32_t limit,
                    const struct transfer *callbacks, struct problem *error);

#endif
