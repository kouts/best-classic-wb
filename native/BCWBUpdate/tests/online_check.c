#include "download.h"
#include "online.h"
#include "vendor/wjcryptlib/WjCryptLib_Sha256.h"

#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define SHA_A "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
#define SHA_B "cb8379ac2098aa165029e3938a51da0bcecfc008fd6795f401178647f96c5b34"
#define A_URL "https://fixture.invalid/a"
#define B_URL "https://fixture.invalid/b"
#define REGULAR(from, to, updater, url, hash) \
    "{\"from\":\"" from "\",\"to\":\"" to "\",\"fresh\":false,\"updater\":" updater \
    ",\"url\":\"" url "\",\"bytes\":3,\"sha256\":\"" hash "\",\"notes\":\"Caf\\u00e9\"}"
#define CATALOGUE(enabled, message, latest, steps) \
    "{\"schema\":1,\"baseline\":\"90.0.0\",\"latest\":\"" latest "\",\"enabled\":" enabled \
    ",\"message\":\"" message "\",\"packNumber\":0,\"steps\":[" steps "]}"

static const char regular[] = CATALOGUE("true", "", "90.0.2",
    REGULAR("90.0.0", "90.0.1", "false", A_URL, SHA_A) ","
    REGULAR("90.0.1", "90.0.2", "false", B_URL, SHA_B));

static void check_routes(void)
{
    static const char *const invalid[] = {
        CATALOGUE("true", "", "90.0.1", REGULAR("90.0.0", "90.0.1", "false", "http://fixture.invalid/a", SHA_A)),
        CATALOGUE("true", "", "90.0.1", REGULAR("90.0.0", "90.0.1", "false", "https:///a", SHA_A)),
        CATALOGUE("true", "", "90.0.1", REGULAR("90.0.0", "90.0.1", "false", "https://bad@fixture.invalid/a", SHA_A)),
        CATALOGUE("true", "", "90.0.1", REGULAR("90.0.0", "90.0.1", "false", "https://fixture.invalid/a b", SHA_A)),
        CATALOGUE("true", "", "90.0.1", REGULAR("90.0.0", "90.0.1", "false", A_URL "\\u2014", SHA_A)),
        CATALOGUE("true", "", "90.0.1", REGULAR("90.0.0", "90.0.1", "false", A_URL "\\u00e9", SHA_A)),
        CATALOGUE("true", "", "90.0.1", REGULAR("90.0.0", "90.0.1", "false", A_URL, "bad")),
        CATALOGUE("true", "No\\u0000tes", "90.0.0", ""),
        CATALOGUE("true", "", "90.0.0", "") "{}"
    };
    struct catalogue catalogue;
    struct online_route route;
    struct problem error = {0};
    for (size_t i = 0; i < sizeof(invalid) / sizeof(*invalid); ++i)
        assert(!parse_catalogue(invalid[i], strlen(invalid[i]), &catalogue, &error));
    assert(parse_catalogue(regular, strlen(regular), &catalogue, &error));
    assert(plan_online(&catalogue, "90.0.0", &route, &error) == ONLINE_READY);
    assert(route.first == 0 && route.count == 2 && route.bytes == 6);
    assert(!strcmp(catalogue.steps[0].notes, "Caf\xe9"));
    assert(plan_online(&catalogue, "90.0.1", &route, &error) == ONLINE_READY && route.first == 1 && route.count == 1);
    assert(plan_online(&catalogue, "90.0.2", &route, &error) == ONLINE_CURRENT);
    assert(plan_online(&catalogue, "90.1.0", &route, &error) == ONLINE_CURRENT);
    assert(plan_online(&catalogue, "89.0.0", &route, &error) == ONLINE_FRESH);
    assert(strstr(error.text, RELEASES_URL));
    catalogue.steps[0].step.updater = true;
    assert(plan_online(&catalogue, "90.0.0", &route, &error) == ONLINE_READY && route.count == 1);
    catalogue.enabled = false;
    assert(plan_online(&catalogue, "90.0.0", &route, &error) == ONLINE_SUSPENDED && !route.count);
    catalogue.enabled = true;
    catalogue.steps[1].fresh = true;
    /* A fresh boundary after a relaunch still blocks the entire offer. */
    assert(plan_online(&catalogue, "90.0.0", &route, &error) == ONLINE_FRESH && !route.count);
    assert(strstr(error.text, RELEASES_URL));
    catalogue.steps[1].fresh = false;
    strcpy(catalogue.steps[1].step.from, "90.0.0");
    assert(plan_online(&catalogue, "90.0.0", &route, &error) == ONLINE_INCOMPLETE && !route.count);
    free_catalogue(&catalogue);

    static const char fresh[] = CATALOGUE("true", "Status\\u2014text", "90.0.2",
        "{\"from\":\"90.0.0\",\"to\":\"90.0.1\",\"fresh\":true,"
        "\"notes\":\"Ready \\u2013 Caf\\u00e9 \\ud83d\\ude80\"},"
        REGULAR("90.0.1", "90.0.2", "false", B_URL, SHA_B));
    assert(parse_catalogue(fresh, strlen(fresh), &catalogue, &error));
    assert(!strcmp(catalogue.message, "Status?text"));
    assert(!strcmp(catalogue.steps[0].notes, "Ready ? Caf\xe9 ?"));
    assert(plan_online(&catalogue, "90.0.0", &route, &error) == ONLINE_FRESH);
    assert(plan_online(&catalogue, "90.0.1", &route, &error) == ONLINE_READY && route.first == 1);
    free_catalogue(&catalogue);
}

enum response { GOOD, CORRUPT, TLS_FAILURE, CANCEL };
struct fake_disk {
    char names[2][PATH_CAP];
    char cached[2][4], temporary[4];
    enum response responses[2];
    unsigned calls[2], promotions, discarded, progress_reports;
    uint64_t free_space;
    bool cancelled;
};

static struct fake_disk *disk;

bool download_https(const char *url, const char *path, uint32_t limit,
                    const struct transfer *callbacks, struct problem *error)
{
    assert(!strcmp(path, "scratch") && limit == 3 && !disk->temporary[0]);
    unsigned index = !strcmp(url, A_URL) ? 0 : 1;
    if (index)
        assert(!strcmp(url, B_URL));
    ++disk->calls[index];
    enum response response = disk->responses[index];
    if (response == TLS_FAILURE)
        return problem(error, "Certificate verification failed.");
    if (response == CANCEL) {
        strcpy(disk->temporary, "a");
        callbacks->progress(callbacks->context, 1);
        disk->cancelled = true;
        assert(callbacks->cancelled(callbacks->context));
        return problem(error, "Download cancelled.");
    }
    strcpy(disk->temporary, response == CORRUPT ? "bad" : index ? "def" : "abc");
    callbacks->progress(callbacks->context, 3);
    return true;
}

static unsigned slot(const struct fake_disk *fake, const char *path)
{
    if (!strcmp(fake->names[0], path))
        return 0;
    assert(!strcmp(fake->names[1], path));
    return 1;
}

static bool cache_valid(void *context, const char *path, const struct identity *expected, bool *valid,
                        struct problem *error)
{
    (void)error;
    const struct fake_disk *fake = context;
    const char *bytes = !strcmp(path, "scratch") ? fake->temporary : fake->cached[slot(fake, path)];
    SHA256_HASH hash;
    uint32_t length = (uint32_t)strlen(bytes);
    Sha256Calculate(bytes, length, &hash);
    *valid = length == expected->size && !memcmp(hash.bytes, expected->digest, sizeof(hash.bytes));
    return true;
}

static bool publish(void *context, const char *path, struct problem *error)
{
    (void)error;
    struct fake_disk *fake = context;
    strcpy(fake->cached[slot(fake, path)], fake->temporary);
    fake->temporary[0] = 0;
    ++fake->promotions;
    return true;
}

static bool discard(void *context, struct problem *error)
{
    (void)error;
    struct fake_disk *fake = context;
    fake->temporary[0] = 0;
    ++fake->discarded;
    return true;
}

static bool space(void *context, uint64_t *free_space, uint64_t *block, struct problem *error)
{
    (void)error;
    *free_space = ((struct fake_disk *)context)->free_space;
    *block = 512;
    return true;
}

static bool cancelled(void *context)
{
    return ((struct fake_disk *)context)->cancelled;
}

static void progress(void *context, const struct step *step, uint64_t done, uint64_t total, uint32_t bytes)
{
    assert(step && bytes <= step->archive.size && done + bytes <= total);
    ++((struct fake_disk *)context)->progress_reports;
}

static void check_cache(void)
{
    struct catalogue catalogue;
    struct online_route route;
    struct problem error = {0};
    assert(parse_catalogue(regular, strlen(regular), &catalogue, &error));
    assert(plan_online(&catalogue, "90.0.0", &route, &error) == ONLINE_READY);
    struct fake_disk fake = {.free_space = 100000};
    disk = &fake;
    for (size_t i = 0; i < 2; ++i)
        cache_path(fake.names[i], &catalogue.steps[i].step.archive);
    assert(!strcmp(fake.names[0], CACHE_ROOT "/ba7816bf8f01cfea414140de.lha"));
    const struct cache_io io = {&fake, "scratch", cache_valid, publish, discard, space, cancelled, progress};
    struct download_size size;
    assert(measure_download(catalogue.steps, route.count, &io, &size, &error) &&
           size.missing == 6 && !fake.calls[0] && !fake.calls[1]);
    fake.free_space = 1;
    assert(!download_updates(catalogue.steps, route.count, &io, &error) &&
           !fake.calls[0] && !fake.calls[1]);
    fake.free_space = 100000;
    fake.responses[1] = TLS_FAILURE;
    assert(!download_updates(catalogue.steps, route.count, &io, &error) &&
           strstr(error.text, "Certificate verification failed"));
    assert(fake.calls[0] == 1 && fake.calls[1] == 1 && fake.promotions == 1 && fake.discarded == 1);
    assert(!strcmp(fake.cached[0], "abc") && !fake.cached[1][0]);

    fake.responses[1] = CORRUPT;
    assert(!download_updates(catalogue.steps, route.count, &io, &error) && strstr(error.text, "SHA-256 mismatch"));
    assert(fake.calls[0] == 1 && fake.calls[1] == 2 && !fake.temporary[0] && fake.promotions == 1);
    fake.responses[1] = CANCEL;
    assert(!download_updates(catalogue.steps, route.count, &io, &error) && strstr(error.text, "cancelled"));
    assert(fake.calls[0] == 1 && fake.calls[1] == 3 && !fake.temporary[0] && fake.promotions == 1);

    fake.cancelled = false;
    fake.responses[1] = GOOD;
    assert(download_updates(catalogue.steps, route.count, &io, &error));
    assert(fake.calls[0] == 1 && fake.calls[1] == 4 && fake.promotions == 2 && fake.progress_reports);
    assert(measure_download(catalogue.steps, route.count, &io, &size, &error) && !size.missing);
    assert(download_updates(catalogue.steps, route.count, &io, &error));
    assert(fake.calls[0] == 1 && fake.calls[1] == 4);

    strcpy(fake.cached[0], "bad");
    fake.cached[1][0] = 0;
    catalogue.steps[0].step.updater = true;
    assert(plan_online(&catalogue, "90.0.0", &route, &error) == ONLINE_READY && route.count == 1);
    assert(download_updates(catalogue.steps, route.count, &io, &error));
    assert(fake.calls[0] == 2 && fake.calls[1] == 4 && !strcmp(fake.cached[0], "abc"));
    free_catalogue(&catalogue);
}

#define UPDATE(from, to, action, hash) \
    "{\"schema\":1,\"kind\":\"update\",\"from\":\"" from "\",\"to\":\"" to \
    "\",\"notes\":\"\",\"updater\":false,\"hooks\":[],\"operations\":[" \
    "{\"action\":\"" action "\",\"type\":\"file\",\"path\":\"Tools/Test\",\"bytes\":3," \
    "\"sha256\":\"" hash "\",\"comment\":\"\",\"protection\":2}]}"

static const char ab[] = UPDATE("90.0.0", "90.0.1", "add", SHA_A);
static const char bc[] = UPDATE("90.0.1", "90.0.2", "replace", SHA_B);
static const char pack[] =
    "{\"schema\":1,\"kind\":\"pack\",\"from\":\"90.0.0\",\"to\":\"90.0.2\","
    "\"notes\":\"\",\"number\":1,\"steps\":["
    "{\"from\":\"90.0.0\",\"to\":\"90.0.1\",\"path\":\"Update-90.0.0-to-90.0.1.lha\","
    "\"updater\":false,\"bytes\":3,\"sha256\":\"" SHA_A "\"},"
    "{\"from\":\"90.0.1\",\"to\":\"90.0.2\",\"path\":\"Update-90.0.1-to-90.0.2.lha\","
    "\"updater\":false,\"bytes\":3,\"sha256\":\"" SHA_B "\"}]}";

struct indexed_fixture {
    bool online;
    unsigned archives, members, active;
};

static char *fixture_manifest(void *context, bool nested, size_t *length, struct problem *error)
{
    (void)error;
    const struct indexed_fixture *fixture = context;
    assert(!fixture->online || nested);
    const char *text = !nested ? pack : fixture->active ? bc : ab;
    *length = strlen(text);
    char *result = malloc(*length);
    assert(result);
    memcpy(result, text, *length);
    return result;
}

static bool fixture_verify(void *context, bool nested, const char *name, const struct identity *expected,
                           bool save, struct problem *error)
{
    (void)error;
    struct indexed_fixture *fixture = context;
    if (save) {
        assert(!nested && fixture->archives < 2);
        fixture->active = fixture->archives++;
        if (fixture->online) {
            char path[PATH_CAP];
            cache_path(path, expected);
            assert(!strcmp(path, name));
        } else {
            const char *names[] = {"Update-90.0.0-to-90.0.1.lha", "Update-90.0.1-to-90.0.2.lha"};
            assert(!strcmp(name, names[fixture->active]));
        }
    } else {
        assert(nested && !strcmp(name, "Files/Tools/Test"));
        ++fixture->members;
    }
    const char *bytes = fixture->active ? "def" : "abc";
    SHA256_HASH hash;
    Sha256Calculate(bytes, 3, &hash);
    return expected->size == 3 && !memcmp(hash.bytes, expected->digest, sizeof(hash.bytes));
}

static bool fixture_installed(void *context, const char *path, uint32_t *size, bool *exists,
                              struct problem *error)
{
    (void)context;
    (void)error;
    assert(!strcmp(path, "Tools/Test") || !strcmp(path, "Tools"));
    *exists = !strcmp(path, "Tools");
    *size = 0;
    return true;
}

static void check_shared_queue(void)
{
    struct catalogue catalogue;
    struct online_route route;
    struct problem error = {0};
    assert(parse_catalogue(regular, strlen(regular), &catalogue, &error));
    assert(plan_online(&catalogue, "90.0.0", &route, &error) == ONLINE_READY);
    struct step selected[2];
    for (size_t i = 0; i < route.count; ++i) {
        selected[i] = catalogue.steps[i].step;
        char path[PATH_CAP];
        cache_path(path, &selected[i].archive);
        assert(strlen(path) < sizeof(selected[i].member));
        strcpy(selected[i].member, path);
    }
    struct indexed_fixture online = {.online = true}, offline = {0};
    struct preview_io online_io = {&online, fixture_manifest, fixture_verify, fixture_installed, NULL};
    struct preview_io offline_io = {&offline, fixture_manifest, fixture_verify, fixture_installed, NULL};
    struct preview from_cache, from_pack;
    assert(build_indexed_preview(selected, route.count, 100000, 512, &online_io, &from_cache, &error));
    assert(build_preview("90.0.0", 300, 100000, 512, &offline_io, &from_pack, &error));
    assert(online.archives == 2 && offline.archives == 2 && online.members == 2 && offline.members == 2);
    assert(from_cache.count == from_pack.count && from_cache.space.unique == 1 && from_pack.space.unique == 1);
    assert(from_cache.space.operations[ADD_FILE] == 1 && from_cache.space.operations[REPLACE_FILE] == 1);
    for (size_t i = 0; i < from_pack.count; ++i) {
        const struct manifest *a = &from_cache.updates[i], *b = &from_pack.updates[i];
        assert(!strcmp(a->from, b->from) && !strcmp(a->to, b->to) && a->updater == b->updater);
        assert(a->operation_count == 1 && b->operation_count == 1);
        assert(!strcmp(a->operations[0].path, b->operations[0].path));
        assert(a->operations[0].action == b->operations[0].action);
        assert(!memcmp(a->operations[0].file.digest, b->operations[0].file.digest, 32));
    }
    free_preview(&from_cache);
    free_preview(&from_pack);
    online.archives = 0;
    selected[0].updater = true;
    assert(!build_indexed_preview(selected, 1, 100000, 512, &online_io, &from_cache, &error));
    assert(strstr(error.text, "does not match"));
    free_catalogue(&catalogue);
}

int main(void)
{
    check_routes();
    check_cache();
    check_shared_queue();
    puts("Catalogue routes, HTTPS failure, cache verification, retry, cancellation and updater stop passed.");
}
