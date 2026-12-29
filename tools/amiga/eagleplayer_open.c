#include <dos/dos.h>
#include <dos/dostags.h>
#include <proto/dos.h>
#include <string.h>
#include <utility/tagitem.h>
#include <workbench/startup.h>

/* EaglePlayer's Shell entry point accepts MP2 project paths via LOADMODULE. */
int main(int argc, char **argv)
{
    char path[1024];
    char command[sizeof(path) * 2 + 64] =
        "SYS:Programs/Eagleplayer/Eagleplayer loadmodule=\"";
    char *end = command + strlen(command);
    struct WBStartup *startup;
    const struct WBArg *project;
    BPTR input, output;
    LONG status = -1;

    if (argc != 0 || !argv)
        return RETURN_ERROR;

    startup = (struct WBStartup *)argv;
    if (startup->sm_NumArgs < 2)
        return RETURN_ERROR;

    project = &startup->sm_ArgList[1];
    if (!project->wa_Lock || !project->wa_Name || !*project->wa_Name ||
        !NameFromLock(project->wa_Lock, path, sizeof(path)) ||
        !AddPart(path, project->wa_Name, sizeof(path)))
        return RETURN_ERROR;

    for (const char *ch = path; *ch; ++ch) {
        if (*ch == '\n' || *ch == '\r')
            return RETURN_ERROR;
        if (*ch == '"' || *ch == '*')
            *end++ = '*';
        *end++ = *ch;
    }
    *end++ = '"';
    *end = '\0';

    input = Open("NIL:", MODE_OLDFILE);
    output = Open("NIL:", MODE_NEWFILE);
    if (input && output) {
        struct TagItem tags[] = {
            {SYS_Asynch, TRUE},
            {SYS_Input, input},
            {SYS_Output, output},
            {NP_StackSize, 16384},
            {TAG_DONE, 0},
        };
        status = SystemTagList(command, tags);
    }
    if (status != -1)
        return RETURN_OK;

    if (input)
        Close(input);
    if (output)
        Close(output);
    return RETURN_ERROR;
}
