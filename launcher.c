#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#include <windows.h>
#include <wchar.h>

int WINAPI wWinMain(HINSTANCE instance,HINSTANCE previous,PWSTR arguments,int show) {
    wchar_t folder[32768],python[32768],command[32768];
    GetModuleFileNameW(NULL,folder,32768);
    wchar_t *last=wcsrchr(folder,L'\\');
    if(!last) return 1;
    *last=0;
    swprintf(python,32768,L"%ls\\runtime\\pythonw.exe",folder);
    swprintf(command,32768,L"\"%ls\" \"%ls\\main.py\" %ls",python,folder,arguments);
    STARTUPINFOW startup={0}; startup.cb=sizeof(startup);
    PROCESS_INFORMATION process={0};
    if(!CreateProcessW(python,command,NULL,NULL,FALSE,0,NULL,folder,&startup,&process)) {
        MessageBoxW(NULL,L"Cannot start the bundled Python runtime. Extract the entire ZIP before launching.",L"High-speed collision demo",MB_OK|MB_ICONERROR);
        return 1;
    }
    WaitForSingleObject(process.hProcess,INFINITE);
    DWORD code=0; GetExitCodeProcess(process.hProcess,&code);
    CloseHandle(process.hThread); CloseHandle(process.hProcess);
    if(code) MessageBoxW(NULL,L"The demo stopped unexpectedly. Run runtime\\python.exe main.py to see the error.",L"High-speed collision demo",MB_OK|MB_ICONERROR);
    return (int)code;
}
