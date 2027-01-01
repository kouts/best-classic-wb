#ifndef BCWB_OFFLINE_DOS_H
#define BCWB_OFFLINE_DOS_H

#include "preview.h"
#include "recovery.h"
#include "online.h"

struct offline_progress {
    void *context;
    bool (*cancelled)(void *context);
    void (*status)(void *context, const char *message);
    void (*wait)(void *context, uint32_t signals);
};

struct online_progress {
    struct offline_progress archive;
    void (*download)(void *, const struct step *, uint64_t, uint64_t, uint32_t);
};

#define STEP_ROOT OP_ROOT "/Step"

bool preview_local(const char *path, const char *version, const struct offline_progress *progress,
                   struct preview *preview, struct problem *error);
bool prepare_local(const char *path, const char *version, const struct preview *approved, bool backup,
                   const struct offline_progress *progress, struct preview *prepared,
                   struct recovery *record, struct problem *error);
bool check_catalogue(const struct online_progress *progress, struct catalogue *catalogue, struct problem *error);
bool inspect_downloads(const struct catalogue_step *steps, size_t count, const struct offline_progress *progress,
                       struct download_size *size, struct problem *error);
bool preview_online(const struct catalogue_step *steps, size_t count, const struct online_progress *progress,
                    struct preview *preview, struct problem *error);
bool prepare_online(const struct catalogue_step *steps, size_t count, bool backup,
                    const struct offline_progress *progress, struct preview *prepared,
                    struct recovery *record, struct problem *error);
bool clear_installed_downloads(const struct recovery *record, struct problem *error);
bool recheck_packages(const struct recovery *record, const struct offline_progress *progress,
                      struct problem *error);
bool extract_step(const struct recovery *record, const struct offline_progress *progress,
                  struct manifest *manifest, struct problem *error);
bool retained_final_manifest(const struct recovery *record, struct manifest *manifest,
                             struct problem *error);
bool clean_step(struct problem *error);
bool clean_operation(size_t count, struct problem *error);
void extracted_path(char path[PATH_CAP], size_t position);
bool recheck_extracted(const char *path, const struct identity *expected,
                       const struct offline_progress *progress, struct problem *error);
bool execute_hook(const struct hook *hook, const struct offline_progress *progress, struct problem *error);

#endif
