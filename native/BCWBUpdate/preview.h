#ifndef BCWB_PREVIEW_H
#define BCWB_PREVIEW_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum {
    VERSION_CAP = 30,
    PATH_CAP = 512,
    MANIFEST_LIMIT = 1024 * 1024,
    MEMBER_LIMIT = 0x7fffffff
};

struct problem {
    char text[PATH_CAP + 96];
};

enum action { ADD_FILE, REPLACE_FILE, REMOVE_FILE, ACTION_COUNT };

struct identity {
    uint32_t size;
    uint8_t digest[32];
};

struct operation {
    char *path, *comment, *after_drawer;
    struct identity file;
    unsigned protection;
    enum action action;
    bool directory, conversion;
};

struct hook {
    const char *path;
    struct identity file;
};

struct step {
    char from[VERSION_CAP], to[VERSION_CAP];
    char member[2 * VERSION_CAP + 16];
    struct identity archive;
    bool updater;
};

struct manifest {
    char from[VERSION_CAP], to[VERSION_CAP];
    char *notes;
    struct operation *operations;
    struct step *steps;
    size_t operation_count, step_count, hook_count;
    struct hook hooks[2];
    bool pack, updater;
};

struct estimate {
    uint64_t archive, nested, extracted, growth, backup, overhead, updater_reserve;
    uint64_t available, block;
    size_t operations[ACTION_COUNT], unique, existing;
};

struct preview {
    struct manifest index;
    struct manifest *updates;
    size_t count;
    struct identity source;
    struct estimate space;
    bool relaunch;
};

struct preview_io {
    void *context;
    char *(*manifest)(void *context, bool nested, size_t *length, struct problem *error);
    bool (*verify)(void *context, bool nested, const char *name, const struct identity *expected,
                   bool save_step, struct problem *error);
    bool (*installed)(void *context, const char *path, uint32_t *size, bool *exists,
                      struct problem *error);
    bool (*cancelled)(void *context);
};

bool problem(struct problem *error, const char *format, ...);
bool valid_version(const char *text);
bool installed_version(char version[VERSION_CAP], char *data, size_t length);
int version_order(const char *left, const char *right);
int path_order(const char *left, const char *right);
bool valid_path(const char *path);
bool parse_manifest(const char *data, size_t length, struct manifest *result, struct problem *error);
void free_manifest(struct manifest *manifest);
bool build_preview(const char *version, uint32_t archive, uint64_t available, uint64_t block,
                   const struct preview_io *io, struct preview *result, struct problem *error);
bool build_indexed_preview(const struct step *steps, size_t count, uint64_t available, uint64_t block,
                           const struct preview_io *io, struct preview *result, struct problem *error);
uint64_t allocated_data(uint64_t bytes, uint64_t block);
uint64_t required_space(const struct estimate *estimate, bool backup);
void free_preview(struct preview *preview);

#endif
