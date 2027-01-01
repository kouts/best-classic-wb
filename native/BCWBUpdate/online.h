#ifndef BCWB_ONLINE_H
#define BCWB_ONLINE_H

#include "preview.h"

#define CACHE_ROOT "SYS:Temp/BCWBUpdate/Downloads"
#define RELEASES_URL "https://github.com/kouts/best-classic-wb/releases"
enum { URL_CAP = 513 };

struct catalogue_step {
    struct step step;
    char *url, *notes;
    bool fresh;
};

struct catalogue {
    char baseline[VERSION_CAP], latest[VERSION_CAP];
    bool enabled;
    char *message;
    size_t count;
    struct catalogue_step *steps;
};

struct online_route {
    size_t first, count;
    uint64_t bytes;
};

enum online_result { ONLINE_READY, ONLINE_CURRENT, ONLINE_SUSPENDED, ONLINE_FRESH, ONLINE_INCOMPLETE };

struct download_size {
    uint64_t missing, available, required;
};

struct cache_io {
    void *context;
    const char *temporary;
    bool (*valid)(void *, const char *, const struct identity *, bool *, struct problem *);
    bool (*publish)(void *, const char *, struct problem *);
    bool (*discard)(void *, struct problem *);
    bool (*space)(void *, uint64_t *, uint64_t *, struct problem *);
    bool (*cancelled)(void *);
    void (*progress)(void *, const struct step *, uint64_t, uint64_t, uint32_t);
};

extern const char catalogue_url[];
bool parse_catalogue(const char *data, size_t length, struct catalogue *out, struct problem *error);
void free_catalogue(struct catalogue *catalogue);
enum online_result plan_online(const struct catalogue *catalogue, const char *installed,
                              struct online_route *route, struct problem *error);
void cache_path(char path[PATH_CAP], const struct identity *identity);
bool measure_download(const struct catalogue_step *steps, size_t count, const struct cache_io *io,
                      struct download_size *size, struct problem *error);
bool download_updates(const struct catalogue_step *steps, size_t count, const struct cache_io *io,
                      struct problem *error);

#endif
