#include "dependency_check.h"

#define JSMN_STATIC
#define JSMN_STRICT
#include "vendor/jsmn/jsmn.h"
#include "vendor/wjcryptlib/WjCryptLib_Sha256.h"

#include <stdbool.h>
#include <string.h>

static bool check_json(void)
{
    static const char document[] = "{\"name\":\"BCWBUpdate\",\"ready\":true}";
    static const char invalid[] = "{\"ready\":true,}";
    jsmntok_t tokens[5];
    jsmn_parser parser;

    jsmn_init(&parser);
    if (jsmn_parse(&parser, document, sizeof(document) - 1, tokens, 5) != 5 ||
        tokens[0].type != JSMN_OBJECT || tokens[0].size != 2 ||
        tokens[2].type != JSMN_STRING ||
        tokens[2].end - tokens[2].start != sizeof("BCWBUpdate") - 1 ||
        memcmp(document + tokens[2].start, "BCWBUpdate", sizeof("BCWBUpdate") - 1) != 0)
        return false;

    jsmn_init(&parser);
    return jsmn_parse(&parser, invalid, sizeof(invalid) - 1, tokens, 5) == JSMN_ERROR_INVAL;
}

static bool check_sha256(void)
{
    /* The 112-byte SHA-256 test vector in RFC 6234, section 8.5. */
    static const char message[] =
        "abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmn"
        "hijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu";
    static const uint8_t expected[] = {
        0xcf, 0x5b, 0x16, 0xa7, 0x78, 0xaf, 0x83, 0x80,
        0x03, 0x6c, 0xe5, 0x9e, 0x7b, 0x04, 0x92, 0x37,
        0x0b, 0x24, 0x9b, 0x11, 0xe8, 0xf0, 0x7a, 0x51,
        0xaf, 0xac, 0x45, 0x03, 0x7a, 0xfe, 0xe9, 0xd1
    };
    const unsigned split = 17;
    Sha256Context context;
    SHA256_HASH digest;

    Sha256Initialise(&context);
    Sha256Update(&context, message, split);
    Sha256Update(&context, message + split, sizeof(message) - 1 - split);
    Sha256Finalise(&context, &digest);
    return memcmp(digest.bytes, expected, sizeof(expected)) == 0;
}

const char *dependency_check(void)
{
    if (!check_json())
        return "The JSON check failed.";
    if (!check_sha256())
        return "The SHA-256 check failed.";
    return NULL;
}
