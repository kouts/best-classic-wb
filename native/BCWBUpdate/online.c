#include "download.h"
#include "online.h"

#include <stdlib.h>
#include <string.h>

const char catalogue_url[] = "https://raw.githubusercontent.com/kouts/best-classic-wb/updates/catalogue.json";

enum online_result plan_online(const struct catalogue *catalogue, const char *installed,
                              struct online_route *route, struct problem *error)
{
    memset(route, 0, sizeof(*route));
    if (!catalogue->enabled) {
        problem(error, "Online updates are suspended. %s", catalogue->message);
        return ONLINE_SUSPENDED;
    }
    if (!valid_version(installed)) {
        problem(error, "The installed release version is invalid.");
        return ONLINE_INCOMPLETE;
    }

    const char *expected = catalogue->baseline;
    size_t start = catalogue->count;
    for (size_t i = 0; i < catalogue->count; ++i) {
        const struct step *step = &catalogue->steps[i].step;
        if (strcmp(step->from, expected)) {
            problem(error, "Online catalogue is incomplete. A release step from BCWB %s is missing.", expected);
            return ONLINE_INCOMPLETE;
        }
        if (!strcmp(step->from, installed))
            start = i;
        expected = step->to;
    }
    if (strcmp(expected, catalogue->latest)) {
        problem(error, "Online catalogue ends at BCWB %s before the announced target %s.",
                expected, catalogue->latest);
        return ONLINE_INCOMPLETE;
    }
    if (version_order(installed, catalogue->latest) >= 0) {
        if (!strcmp(installed, catalogue->latest))
            problem(error, "BCWB %s is up to date.", installed);
        else
            problem(error, "BCWB %s is newer than the latest online release, %s.", installed, catalogue->latest);
        return ONLINE_CURRENT;
    }
    if (version_order(installed, catalogue->baseline) < 0) {
        problem(error, "A fresh installation is required. Online updates start at BCWB %s.\n"
                "Get the full installer from:\n" RELEASES_URL, catalogue->baseline);
        return ONLINE_FRESH;
    }
    if (start == catalogue->count) {
        problem(error, "Online catalogue has no route from installed BCWB %s to %s.", installed, catalogue->latest);
        return ONLINE_INCOMPLETE;
    }
    for (size_t i = start; i < catalogue->count; ++i)
        if (catalogue->steps[i].fresh) {
            problem(error, "A fresh installation is required to reach BCWB %s.\n"
                    "Get the full installer from:\n" RELEASES_URL "\n%s",
                    catalogue->steps[i].step.to, catalogue->steps[i].notes);
            return ONLINE_FRESH;
        }
    route->first = start;
    for (size_t i = start; i < catalogue->count; ++i) {
        const struct step *step = &catalogue->steps[i].step;
        ++route->count;
        route->bytes += step->archive.size;
        if (step->updater)
            break;
    }
    return ONLINE_READY;
}

void cache_path(char path[PATH_CAP], const struct identity *identity)
{
    static const char digits[] = "0123456789abcdef";
    strcpy(path, CACHE_ROOT "/");
    char *tail = path + sizeof(CACHE_ROOT);
    for (unsigned i = 0; i < 12; ++i) {
        *tail++ = digits[identity->digest[i] >> 4];
        *tail++ = digits[identity->digest[i] & 15];
    }
    strcpy(tail, ".lha");
}

static bool abort_download(const struct cache_io *io, struct problem *error)
{
    if (!io->cancelled || !io->cancelled(io->context))
        return false;
    problem(error, "Download cancelled.");
    return true;
}

static bool cache_measure(const struct catalogue_step *steps, size_t count, const struct cache_io *io,
                          struct download_size *size, bool *cached, struct problem *error)
{
    memset(size, 0, sizeof(*size));
    uint64_t block;
    if (!io->space(io->context, &size->available, &block, error))
        return false;
    if (!block)
        return problem(error, "Invalid disk block size for the download cache.");
    for (size_t i = 0; i < count; ++i) {
        const struct identity *identity = &steps[i].step.archive;
        char path[PATH_CAP];
        bool valid;
        cache_path(path, identity);
        if (abort_download(io, error) || !io->valid(io->context, path, identity, &valid, error))
            return false;
        if (cached)
            cached[i] = valid;
        if (!valid) {
            size->missing += identity->size;
            size->required += allocated_data(identity->size, block) + 3 * block;
        }
    }
    return true;
}

bool measure_download(const struct catalogue_step *steps, size_t count, const struct cache_io *io,
                      struct download_size *size, struct problem *error)
{
    return cache_measure(steps, count, io, size, NULL, error);
}

struct download_progress {
    const struct cache_io *io;
    const struct step *step;
    uint64_t done, total;
};

static bool transfer_cancelled(void *context)
{
    const struct download_progress *progress = context;
    const struct cache_io *io = progress->io;
    return io->cancelled && io->cancelled(io->context);
}

static void transfer_progress(void *context, uint32_t bytes)
{
    const struct download_progress *progress = context;
    const struct cache_io *io = progress->io;
    if (io->progress)
        io->progress(io->context, progress->step, progress->done, progress->total, bytes);
}

static bool download_step(const struct catalogue_step *item, struct download_progress *progress, struct problem *error)
{
    const struct cache_io *io = progress->io;
    const struct identity *identity = &item->step.archive;
    uint64_t free_space, block;
    if (!io->space(io->context, &free_space, &block, error))
        return false;
    if (!block)
        return problem(error, "Invalid disk block size for the download cache.");
    if (free_space < allocated_data(identity->size, block) + 3 * block)
        return problem(error, "Not enough disk space to download update %s.", item->step.to);
    struct transfer transfer = {progress, transfer_cancelled, transfer_progress};
    transfer_progress(progress, 0);
    bool valid = false;
    bool ok = download_https(item->url, io->temporary, identity->size, &transfer, error) &&
              !abort_download(io, error) &&
              io->valid(io->context, io->temporary, identity, &valid, error);
    if (ok && !valid)
        ok = problem(error, "Download size or SHA-256 mismatch for update %s.", item->step.to);
    if (ok) {
        char path[PATH_CAP];
        cache_path(path, identity);
        ok = io->publish(io->context, path, error);
    }
    if (!ok) {
        struct problem cleanup = {0};
        if (!io->discard(io->context, &cleanup) && !error->text[0])
            *error = cleanup;
    }
    return ok;
}

bool download_updates(const struct catalogue_step *steps, size_t count, const struct cache_io *io,
                      struct problem *error)
{
    if (!count)
        return problem(error, "There are no updates to download.");
    bool *cached = calloc(count, sizeof(*cached));
    if (!cached)
        return problem(error, "Out of memory checking cached updates.");
    struct download_size size;
    bool ok = cache_measure(steps, count, io, &size, cached, error);
    if (ok && size.required > size.available)
        ok = problem(error, "Not enough disk space for the downloads. Free space and try again.");
    struct download_progress progress = {.io = io};
    if (ok)
        progress.total = size.missing;
    for (size_t i = 0; ok && i < count; ++i) {
        if (abort_download(io, error)) {
            ok = false;
        } else if (!cached[i]) {
            progress.step = &steps[i].step;
            ok = download_step(&steps[i], &progress, error);
            if (ok)
                progress.done += steps[i].step.archive.size;
        }
    }
    free(cached);
    return ok;
}
