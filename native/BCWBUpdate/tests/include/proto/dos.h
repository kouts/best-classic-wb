#include <dos/dos.h>
struct MsgPort *DeviceProc(STRPTR path);
LONG DoPkt(struct MsgPort *handler, LONG action, LONG, LONG, LONG, LONG, LONG);
BPTR Lock(STRPTR path, LONG mode);
void UnLock(BPTR lock);
LONG IoErr(void);
BPTR Open(STRPTR path, LONG mode);
LONG Read(BPTR file, void *data, LONG length);
LONG Write(BPTR file, void *data, LONG length);
LONG Close(BPTR file);
LONG DeleteFile(STRPTR path);
LONG Rename(STRPTR path, STRPTR dest);
LONG SetProtection(STRPTR path, LONG mask);
