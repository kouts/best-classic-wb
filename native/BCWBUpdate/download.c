#include "download.h"
#include "vendor/aminetxduo/fetchurl.h"
#include "vendor/aminetxduo/tlslib.h"
#include "vendor/aminetxduo/tls.h"

#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/bsdsocket.h>
#include <sys/ioctl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <sys/filio.h>

struct Library *SocketBase;
static struct Library *TLSBase;

#define TLS_DIR "SYS:Libs/BCWBUpdate/"
#define HOPS 6

/* Keep large buffers off the Workbench stack. Only one transfer is active. */
struct request {
    const struct transfer *callbacks;
    struct problem *error;
    FetchUrl url[2];
    char request[FETCH_URL_MAX + 256], headers[FETCH_HEAD_MAX];
    unsigned char data[8192];
    uint32_t limit, total;
    BPTR file;
    LONG fd;
    struct TLSConnection *tls;
};

static bool cancelled(struct request *r)
{
    if (!r->callbacks->cancelled || !r->callbacks->cancelled(r->callbacks->context))
        return false;
    problem(r->error, "Download cancelled.");
    return true;
}

static bool safe_url(const char *url)
{
    for (const unsigned char *p = (const unsigned char *)url; *p; ++p)
        if (*p <= 32 || *p >= 127 || *p == '\\')
            return false;
    return *url != 0;
}

static bool connected(struct request *r, struct sockaddr_in *address)
{
    LONG mode = 1;
    if (r->fd < 0 || r->fd >= FD_SETSIZE || IoctlSocket(r->fd, FIONBIO, (char *)&mode))
        return problem(r->error, "Could not open a TCP socket. Check your connection.");
    if (connect(r->fd, (struct sockaddr *)address, sizeof(*address)) != 0) {
        /* Do not depend on a particular stack's value of EINPROGRESS. */
        for (int i = 0; ; ++i) {
            if (cancelled(r))
                return false;
            if (i == 100)
                return problem(r->error, "Timed out connecting to the update server.");
            fd_set writable;
            FD_ZERO(&writable);
            FD_SET(r->fd, &writable);
            struct timeval timeout = {.tv_secs = 0, .tv_micro = 100000};
            LONG ready = WaitSelect(r->fd + 1, NULL, &writable, NULL, &timeout, NULL);
            if (!ready)
                continue;
            LONG code = 0;
            socklen_t len = sizeof(code);
            if (ready < 0 || getsockopt(r->fd, SOL_SOCKET, SO_ERROR, &code, &len) || code)
                return problem(r->error, "Could not connect to the update server. Check your connection.");
            break;
        }
    }
    mode = 0;
    return !IoctlSocket(r->fd, FIONBIO, (char *)&mode) ||
           problem(r->error, "Could not configure the download socket.");
}

static bool open_server(struct request *r, FetchUrl *url)
{
    if (!url->secure || !safe_url(url->host) || !safe_url(url->path))
        return problem(r->error, "The update server must use HTTPS, including redirects.");
    struct hostent *host = gethostbyname(url->host);
    if (cancelled(r))
        return false;
    if (!host || host->h_addrtype != AF_INET || host->h_length != 4 ||
        !host->h_addr_list || !host->h_addr_list[0])
        return problem(r->error, "Could not resolve %s. Connect to the Internet and try again.", url->host);
    struct sockaddr_in address = {.sin_len = sizeof(address), .sin_family = AF_INET,
                                  .sin_port = url->port}; /* Big-endian 68k. */
    memcpy(&address.sin_addr, host->h_addr_list[0], 4);
    r->fd = socket(AF_INET, SOCK_STREAM, 0);
    if (!connected(r, &address) || cancelled(r))
        return false;

    LONG why = 0;
    struct TagItem tags[] = {
        {TLSA_HostName, (ULONG)url->host},
        {TLSA_TrustStore, (ULONG)TLS_DIR "certificates"},
        {TLSA_NoResume, TRUE}, {TLSA_SessionFile, (ULONG)""},
        {TLSA_Timeout, 15000}, {TLSA_RecordBuffer, 18432},
        {TLSA_Error, (ULONG)&why}, {TAG_DONE, 0}
    };
    r->tls = TLSOpenA(SocketBase, r->fd, tags);
    if (!r->tls)
        return problem(r->error, "Could not verify HTTPS for %s. %s", url->host, TLSErrorString(why));
    struct TLSInfo info = {.ti_Size = sizeof(info)};
    if (TLSInfo(r->tls, &info) != TLS_OK || !info.ti_Verified || !info.ti_ExpiryChecked || info.ti_Resumed)
        return problem(r->error, "Could not verify the certificate for %s. Check the Amiga clock.", url->host);
    return true;
}

static bool send_request(struct request *r, const FetchUrl *url)
{
    char authority[FETCH_AUTHORITY_MAX];
    if (!fetch_url_authority(url, authority, sizeof(authority)))
        return problem(r->error, "Invalid update host.");
    int len = snprintf(r->request, sizeof(r->request),
        "GET %s HTTP/1.0\r\nHost: %s\r\nUser-Agent: BCWBUpdate/1\r\n"
        "Accept-Encoding: identity\r\nConnection: close\r\n\r\n", url->path, authority);
    if (len <= 0 || (size_t)len >= sizeof(r->request))
        return problem(r->error, "Update URL too long.");
    for (int sent = 0; sent < len; ) {
        if (cancelled(r))
            return false;
        LONG n = TLSWrite(r->tls, r->request + sent, len - sent);
        if (n <= 0)
            return problem(r->error, "Could not send request to %s.", url->host);
        sent += n;
    }
    return true;
}

/* Poll between records so a quiet server does not block the window for the
 * full read timeout. TLSWaitSelect also sees buffered plaintext. */
static bool wait_for_data(struct request *r)
{
    struct TLSConnection *connections[] = {r->tls, NULL};
    for (unsigned i = 0; i < 150; ++i) {
        if (cancelled(r))
            return false;
        fd_set readable;
        FD_ZERO(&readable);
        FD_SET(r->fd, &readable);
        struct timeval timeout = {.tv_secs = 0, .tv_micro = 100000};
        struct TLSSelect select = {
            .ts_Size = sizeof(select), .ts_SocketBase = SocketBase,
            .ts_NFds = r->fd + 1, .ts_Read = &readable, .ts_Timeout = &timeout,
            .ts_Connections = connections
        };
        LONG ready = TLSWaitSelect(&select);
        if (ready > 0)
            return true;
        if (ready < 0)
            return problem(r->error, "Error waiting for HTTPS data.");
    }
    return problem(r->error, "Timed out waiting for HTTPS data.");
}

static bool receive_response(struct request *r, const FetchUrl *url, FetchUrl *next, bool *redirect)
{
    FetchHead head;
    fetch_head_start(&head, r->headers, sizeof(r->headers));
    unsigned long length = 0;
    int interim = 0;
    bool counted = false;
    *redirect = false;
    for (;;) {
        if (!wait_for_data(r))
            return false;
        LONG n = TLSRead(r->tls, r->data, sizeof(r->data));
        if (n < 0)
            return problem(r->error, "Error receiving HTTPS data from %s.", url->host);
        if (!n)
            return (head.complete && r->total && (!counted || length == r->total)) ||
                   problem(r->error, "Incomplete download from %s.", url->host);
        unsigned char *body = r->data;
        while (!head.complete && n) {
            unsigned long used = fetch_head_feed(&head, body, n);
            if (head.truncated || memchr(body, 0, used))
                return problem(r->error, "Invalid or oversized response headers.");
            body += used;
            n -= used;
            if (!head.complete)
                break;
            unsigned long code = fetch_head_status(&head);
            if (fetch_head_interim(code) && ++interim <= 4) {
                fetch_head_start(&head, r->headers, sizeof(r->headers));
                continue;
            }
            if (code == 301 || code == 302 || code == 303 || code == 307 || code == 308) {
                const char *to = fetch_head_field(&head, "location:");
                if (!to || !fetch_head_value(to, r->request, sizeof(r->request)) ||
                    !safe_url(r->request) || fetch_url_resolve(url, r->request, next) != FETCH_URL_OK ||
                    !next->secure)
                    return problem(r->error, "Invalid or insecure redirect. Only HTTPS is supported.");
                *redirect = true;
                return true;
            }
            if (code != 200)
                return problem(r->error, "Update server %s returned HTTP %lu.", url->host, code);
            /* We request HTTP/1.0 identity transfers. Never save encoded framing as a file. */
            if (fetch_head_field(&head, "transfer-encoding:") || fetch_head_field(&head, "content-encoding:"))
                return problem(r->error, "Unsupported server transfer encoding.");
            counted = fetch_head_content_length(&head, &length);
            if ((counted && (!length || length > r->limit)) ||
                (!counted && fetch_head_field(&head, "content-length:")))
                return problem(r->error, "Unexpected download size.");
        }
        if (!n)
            continue;
        if ((uint32_t)n > r->limit - r->total || (counted && r->total + n > length))
            return problem(r->error, "Download exceeds expected size.");
        if (Write(r->file, body, n) != n)
            return problem(r->error, "Could not save the download. Check disk space.");
        r->total += n;
        if (r->callbacks->progress)
            r->callbacks->progress(r->callbacks->context, r->total);
        if (counted && r->total == length)
            return !cancelled(r);
    }
}

static bool transfer_file(struct request *r, const char *source)
{
    if (!safe_url(source) || strncmp(source, "https://", 8) ||
        fetch_url_parse(source, r->url) != FETCH_URL_OK || !r->url->secure)
        return problem(r->error, "Expected a valid HTTPS update address.");
    for (unsigned hop = 0; hop <= HOPS; ++hop) {
        FetchUrl *url = &r->url[hop % 2];
        bool redirect = false;
        r->fd = -1;
        r->tls = NULL;
        bool ok = !cancelled(r) && open_server(r, url) && send_request(r, url) &&
                  receive_response(r, url, &r->url[1 - hop % 2], &redirect);
        if (r->tls)
            TLSClose(r->tls);
        if (r->fd >= 0)
            CloseSocket(r->fd);
        if (!ok || !redirect)
            return ok;
    }
    return problem(r->error, "Too many HTTPS redirects.");
}

bool download_https(const char *url, const char *path, uint32_t limit,
                    const struct transfer *callbacks, struct problem *error)
{
    BPTR existing = Lock((STRPTR)path, ACCESS_READ);
    if (existing) {
        UnLock(existing);
        return problem(error, "Download destination already exists: %s.", path);
    }
    if (IoErr() != ERROR_OBJECT_NOT_FOUND)
        return problem(error, "Could not check the download path: %s.", path);

    /* Do not load an inactive TCP/IP stack from disk. */
    Forbid();
    bool online = FindName(&SysBase->LibList, (STRPTR)"bsdsocket.library") != NULL;
    Permit();
    if (!online || !(SocketBase = OpenLibrary("bsdsocket.library", 4)))
        return problem(error, "No active Internet connection. Connect first and try again, or open a local LHA.");
    TLSBase = OpenLibrary(TLS_DIR "tls.library", TLS_LIB_VERSION);
    if (!TLSBase) {
        CloseLibrary(SocketBase);
        return problem(error, "HTTPS requires " TLS_DIR "tls.library. You can still open a local LHA.");
    }
    bool ok = false;
    struct request *r = calloc(1, sizeof(*r));
    if (!r) {
        problem(error, "Out of memory starting the download.");
    } else {
        r->callbacks = callbacks;
        r->error = error;
        r->limit = limit;
        r->file = Open((STRPTR)path, MODE_NEWFILE);
        if (!r->file) {
            problem(error, "Could not create %s.", path);
        } else {
            ok = transfer_file(r, url);
            if (!Close(r->file) && ok)
                ok = problem(error, "Could not finish saving %s.", path);
            if (!ok)
                DeleteFile((STRPTR)path);
        }
        free(r);
    }
    CloseLibrary(TLSBase);
    CloseLibrary(SocketBase);
    return ok;
}
