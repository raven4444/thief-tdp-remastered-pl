/*
 * langhook — proxy D3DCOMPILER_47.dll dla Thief: The Dark Project Remastered (Kex)
 *
 * Cel: zamontować dodatkowe archiwa .kpf z folderu <gra>\lang\ razem z archiwami
 * wbudowanymi (base/thief/thiefee/t1vault.kpf), czyli ZANIM silnik zbuduje listę
 * języków. Dzięki temu localization/loc_*.txt z naszego archiwum jest widoczne
 * jak język wbudowany — bez modyfikowania plików gry.
 *
 * Jak to działa:
 *  1. Proxy: eksportujemy wszystkie funkcje D3DCOMPILER_47 i przekazujemy je do
 *     systemowej biblioteki (System32).
 *  2. W pamięci exe szukamy napisu "t1vault.kpf" i instrukcji
 *        lea rdx, "t1vault.kpf" ; lea rcx, g_pakFile ; call [rax+SLOT]
 *     Stąd mamy adres globalnego obiektu systemu plików i numer slotu w vtable
 *     metody montującej archiwum: AddArchive(this, const char *name, flags).
 *  3. Przechwytujemy CreateFileW/CreateFileA w tabeli importów exe. Przy każdym
 *     wywołaniu sprawdzamy, czy obiekt ma już vtable; jeśli tak — podmieniamy
 *     wpis SLOT w vtable na własną funkcję (kod exe pozostaje nietknięty).
 *  4. Nasza funkcja woła oryginał, a po zamontowaniu "t1vault.kpf" montuje
 *     każdy plik <gra>\lang\*.kpf z tymi samymi flagami, a potem
 *     <gra>\lang\<język>\*.kpf dla języka z kexengine.cfg (g_language) —
 *     np. lang\pl\ ze Skarbcem, który ma być po polsku tylko przy polskim.
 *     Zmiana języka w menu działa dla lang\<język>\ dopiero po restarcie gry.
 *
 * Log: <gra>\lang\langhook.log
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

/* ------------------------------------------------------------------ */
/* Proxy D3DCOMPILER_47                                                 */
/* ------------------------------------------------------------------ */

#define D3D_EXPORTS(X)                                                   \
    X(D3DAssemble) X(DebugSetMute) X(D3DCompile) X(D3DCompile2)          \
    X(D3DCompileFromFile) X(D3DCompressShaders) X(D3DCreateBlob)         \
    X(D3DCreateFunctionLinkingGraph) X(D3DCreateLinker)                  \
    X(D3DDecompressShaders) X(D3DDisassemble) X(D3DDisassemble10Effect)  \
    X(D3DDisassemble11Trace) X(D3DDisassembleRegion) X(D3DGetBlobPart)   \
    X(D3DGetDebugInfo) X(D3DGetInputAndOutputSignatureBlob)              \
    X(D3DGetInputSignatureBlob) X(D3DGetOutputSignatureBlob)             \
    X(D3DGetTraceInstructionOffsets) X(D3DLoadModule) X(D3DPreprocess)   \
    X(D3DReadFileToBlob) X(D3DReflect) X(D3DReflectLibrary)              \
    X(D3DReturnFailure1) X(D3DSetBlobPart) X(D3DStripShader)             \
    X(D3DWriteBlobToFile)

/* Wskaźniki do prawdziwych funkcji (globalne — używane przez stuby asm). */
#define DECL_PTR(n) void *p_##n = NULL;
D3D_EXPORTS(DECL_PTR)

/* Stub: skok pośredni przez wskaźnik — argumenty i stos zostają nietknięte. */
#define STUB(n) __asm__(".text\n.globl " #n "\n" #n ":\n\tjmp *p_" #n "(%rip)\n");
D3D_EXPORTS(STUB)

static HMODULE g_real;

static void load_real_d3dcompiler(void)
{
    wchar_t path[MAX_PATH];
    UINT n = GetSystemDirectoryW(path, MAX_PATH);
    if (n == 0 || n > MAX_PATH - 32) return;
    wcscat(path, L"\\D3DCOMPILER_47.dll");
    g_real = LoadLibraryW(path);
    if (!g_real) return;
#define RESOLVE(n) p_##n = (void *)GetProcAddress(g_real, #n);
    D3D_EXPORTS(RESOLVE)
}

/* ------------------------------------------------------------------ */
/* Log                                                                  */
/* ------------------------------------------------------------------ */

static wchar_t g_gameDir[MAX_PATH];   /* folder exe, bez końcowego '\' */
static FILE *g_log;

static void logmsg(const char *fmt, ...)
{
    if (!g_log) return;
    SYSTEMTIME t;
    GetLocalTime(&t);
    fprintf(g_log, "%02d:%02d:%02d.%03d ", t.wHour, t.wMinute, t.wSecond, t.wMilliseconds);
    va_list ap;
    va_start(ap, fmt);
    vfprintf(g_log, fmt, ap);
    va_end(ap);
    fputc('\n', g_log);
    fflush(g_log);
}

static void open_log(void)
{
    wchar_t path[MAX_PATH];
    _snwprintf(path, MAX_PATH, L"%ls\\lang", g_gameDir);
    CreateDirectoryW(path, NULL);
    _snwprintf(path, MAX_PATH, L"%ls\\lang\\langhook.log", g_gameDir);
    g_log = _wfopen(path, L"w");
}

/* ------------------------------------------------------------------ */
/* Skanowanie exe                                                       */
/* ------------------------------------------------------------------ */

static uint8_t *g_base;
static size_t g_imageSize;
static uint8_t *g_pakObj;      /* globalny obiekt systemu plików */
static unsigned g_slotOff;     /* offset metody AddArchive w vtable (np. 0x28) */

static IMAGE_NT_HEADERS *nt_headers(uint8_t *base)
{
    IMAGE_DOS_HEADER *dos = (IMAGE_DOS_HEADER *)base;
    return (IMAGE_NT_HEADERS *)(base + dos->e_lfanew);
}

static IMAGE_SECTION_HEADER *find_section(uint8_t *base, const char *name)
{
    IMAGE_NT_HEADERS *nt = nt_headers(base);
    IMAGE_SECTION_HEADER *s = IMAGE_FIRST_SECTION(nt);
    for (unsigned i = 0; i < nt->FileHeader.NumberOfSections; i++, s++)
        if (strncmp((const char *)s->Name, name, IMAGE_SIZEOF_SHORT_NAME) == 0)
            return s;
    return NULL;
}

static uint8_t *memfind(uint8_t *hay, size_t hayLen, const void *needle, size_t len)
{
    if (hayLen < len) return NULL;
    for (size_t i = 0; i + len <= hayLen; i++)
        if (memcmp(hay + i, needle, len) == 0) return hay + i;
    return NULL;
}

static int locate_pak_object(void)
{
    IMAGE_SECTION_HEADER *text = find_section(g_base, ".text");
    IMAGE_SECTION_HEADER *rdata = find_section(g_base, ".rdata");
    if (!text || !rdata) {
        logmsg("BLAD: brak sekcji .text/.rdata");
        return 0;
    }
    uint8_t *rd = g_base + rdata->VirtualAddress;
    static const char kName[] = "t1vault.kpf";   /* sizeof zawiera '\0' */
    uint8_t *str = memfind(rd, rdata->Misc.VirtualSize, kName, sizeof(kName));
    if (!str) {
        logmsg("BLAD: nie znaleziono napisu t1vault.kpf");
        return 0;
    }

    uint8_t *code = g_base + text->VirtualAddress;
    size_t len = text->Misc.VirtualSize;
    for (size_t i = 0; i + 17 < len; i++) {
        uint8_t *p = code + i;
        /* lea rdx, [rip+rel32] -> "t1vault.kpf" */
        if (p[0] != 0x48 || p[1] != 0x8D || p[2] != 0x15) continue;
        if (p + 7 + *(int32_t *)(p + 3) != str) continue;
        /* lea rcx, [rip+rel32] -> obiekt */
        if (p[7] != 0x48 || p[8] != 0x8D || p[9] != 0x0D) {
            logmsg("UWAGA: lea rdx znalezione (RVA 0x%zx), ale brak lea rcx", (size_t)(p - g_base));
            continue;
        }
        uint8_t *obj = p + 14 + *(int32_t *)(p + 10);
        /* call [rax+disp8] */
        if (p[14] != 0xFF || p[15] != 0x50) {
            logmsg("UWAGA: brak call [rax+disp8] po lea (RVA 0x%zx)", (size_t)(p - g_base));
            continue;
        }
        g_pakObj = obj;
        g_slotOff = p[16];
        logmsg("Znaleziono: wywolanie RVA 0x%zx, obiekt RVA 0x%zx, slot vtable +0x%x",
               (size_t)(p - g_base), (size_t)(obj - g_base), g_slotOff);
        return 1;
    }
    logmsg("BLAD: nie znaleziono odwolania do t1vault.kpf w kodzie");
    return 0;
}

/* ------------------------------------------------------------------ */
/* Hook AddArchive (przez vtable)                                       */
/* ------------------------------------------------------------------ */

typedef uintptr_t (*AddArchive_t)(void *self, const char *name, uintptr_t flags);
static AddArchive_t g_origAdd;
static volatile LONG g_vtPatched;
static volatile LONG g_langMounted;

/* Silnik może trzymać wskaźnik do nazwy — dlatego bufory statyczne. */
#define MAX_LANG_KPF 32
static char g_langNames[MAX_LANG_KPF][MAX_PATH];
static int g_langCount;

/* Montuje <gra>\<subdir>\*.kpf (subdir np. "lang" albo "lang\pl"). */
static void mount_dir(void *self, uintptr_t flags, const char *subdir)
{
    wchar_t pattern[MAX_PATH];
    _snwprintf(pattern, MAX_PATH, L"%ls\\%hs\\*.kpf", g_gameDir, subdir);
    WIN32_FIND_DATAW fd;
    HANDLE h = FindFirstFileW(pattern, &fd);
    if (h == INVALID_HANDLE_VALUE) {
        logmsg("Brak plikow %s\\*.kpf — nic do zamontowania", subdir);
        return;
    }
    do {
        if (fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) continue;
        if (g_langCount >= MAX_LANG_KPF) {
            logmsg("UWAGA: limit %d archiwow, reszta pominieta", MAX_LANG_KPF);
            break;
        }
        char file[MAX_PATH];
        if (!WideCharToMultiByte(CP_UTF8, 0, fd.cFileName, -1, file, sizeof(file), NULL, NULL))
            continue;
        char *name = g_langNames[g_langCount++];
        snprintf(name, MAX_PATH, "%s\\%s", subdir, file);
        uintptr_t r = g_origAdd(self, name, flags);
        logmsg("Montuje %s (flags 0x%llx) -> 0x%llx", name,
               (unsigned long long)flags, (unsigned long long)r);
    } while (FindNextFileW(h, &fd));
    FindClose(h);
}

/* Folder „Zapisane gry” użytkownika (bez końcowego '\'). Wołane poza DllMain,
 * więc wolno ładować shell32/ole32. Zapas: %USERPROFILE%\Saved Games. */
static int saved_games_dir(wchar_t *out, size_t cap)
{
    static const GUID kSavedGames =   /* FOLDERID_SavedGames */
        {0x4C5C32FF, 0xBB9D, 0x43B0, {0xB5, 0xB4, 0x2D, 0x72, 0xE5, 0x4E, 0xAA, 0xA4}};
    typedef HRESULT (WINAPI *SHGetKnownFolderPath_t)(const GUID *, DWORD, HANDLE, PWSTR *);
    typedef void (WINAPI *CoTaskMemFree_t)(void *);
    HMODULE sh = LoadLibraryW(L"shell32.dll");
    HMODULE ole = LoadLibraryW(L"ole32.dll");
    SHGetKnownFolderPath_t getPath = sh ? (SHGetKnownFolderPath_t)GetProcAddress(sh, "SHGetKnownFolderPath") : NULL;
    CoTaskMemFree_t memFree = ole ? (CoTaskMemFree_t)GetProcAddress(ole, "CoTaskMemFree") : NULL;
    PWSTR p = NULL;
    if (getPath && getPath(&kSavedGames, 0, NULL, &p) == S_OK && p) {
        _snwprintf(out, cap, L"%ls", p);
        if (memFree) memFree(p);
        return 1;
    }
    wchar_t home[MAX_PATH];
    if (!GetEnvironmentVariableW(L"USERPROFILE", home, MAX_PATH)) return 0;
    _snwprintf(out, cap, L"%ls\\Saved Games", home);
    return 1;
}

/* Język gry z kexengine.cfg (linia: seta g_language "pl"). Pusty, gdy brak. */
static void read_game_language(char *lang, size_t cap)
{
    lang[0] = 0;
    wchar_t dir[MAX_PATH], cfg[MAX_PATH];
    if (!saved_games_dir(dir, MAX_PATH)) {
        logmsg("Nie znaleziono folderu Zapisane gry");
        return;
    }
    _snwprintf(cfg, MAX_PATH, L"%ls\\Nightdive Studios\\Thief Remastered\\kexengine.cfg", dir);
    FILE *f = _wfopen(cfg, L"r");
    if (!f) {
        logmsg("Brak %ls — jezyk nieznany", cfg);
        return;
    }
    char line[512];
    while (fgets(line, sizeof(line), f)) {
        char val[64];
        if (sscanf(line, " seta g_language \"%63[^\"]\"", val) == 1 ||
            sscanf(line, " set g_language \"%63[^\"]\"", val) == 1) {
            snprintf(lang, cap, "%s", val);
        }
    }
    fclose(f);
    logmsg("Jezyk gry (g_language): \"%s\"", lang);
}

static void mount_lang_archives(void *self, uintptr_t flags)
{
    /* wspólne: lang\*.kpf (np. thief_pl.kpf — dodaje język do listy) */
    mount_dir(self, flags, "lang");

    /* tylko dla wybranego języka: lang\<kod>\*.kpf (np. lang\pl\ — Skarbiec) */
    char lang[64];
    read_game_language(lang, sizeof(lang));
    for (const char *c = lang; *c; c++)   /* kod języka bez ścieżek i znaków specjalnych */
        if (!((*c >= 'a' && *c <= 'z') || (*c >= 'A' && *c <= 'Z') || (*c >= '0' && *c <= '9') || *c == '-' || *c == '_'))
            lang[0] = 0;
    if (lang[0]) {
        char sub[80];
        snprintf(sub, sizeof(sub), "lang\\%s", lang);
        mount_dir(self, flags, sub);
    }
}

static uintptr_t hooked_AddArchive(void *self, const char *name, uintptr_t flags)
{
    uintptr_t r = g_origAdd(self, name, flags);
    logmsg("AddArchive(\"%s\", 0x%llx) -> 0x%llx", name ? name : "(null)",
           (unsigned long long)flags, (unsigned long long)r);
    if (name && _stricmp(name, "t1vault.kpf") == 0 &&
        InterlockedCompareExchange(&g_langMounted, 1, 0) == 0)
        mount_lang_archives(self, flags);
    return r;
}

static int in_image(const void *p)
{
    return (const uint8_t *)p >= g_base && (const uint8_t *)p < g_base + g_imageSize;
}

static void try_patch_vtable(void)
{
    if (g_vtPatched || !g_pakObj) return;
    void **vt = *(void ***)g_pakObj;
    if (!vt || !in_image(vt)) return;            /* obiekt jeszcze nie skonstruowany */
    if (InterlockedCompareExchange(&g_vtPatched, 1, 0) != 0) return;

    void **slot = (void **)((uint8_t *)vt + g_slotOff);
    DWORD old;
    if (!VirtualProtect(slot, sizeof(void *), PAGE_READWRITE, &old)) {
        logmsg("BLAD: VirtualProtect na vtable (%lu)", GetLastError());
        return;
    }
    g_origAdd = (AddArchive_t)*slot;
    *slot = (void *)hooked_AddArchive;
    VirtualProtect(slot, sizeof(void *), old, &old);
    logmsg("Podmieniono vtable RVA 0x%zx +0x%x (oryginal RVA 0x%zx)",
           (size_t)((uint8_t *)vt - g_base), g_slotOff,
           (size_t)((uint8_t *)g_origAdd - g_base));
}

/* ------------------------------------------------------------------ */
/* Hook IAT: CreateFileW / CreateFileA w exe                            */
/* ------------------------------------------------------------------ */

typedef HANDLE (WINAPI *CreateFileW_t)(LPCWSTR, DWORD, DWORD, LPSECURITY_ATTRIBUTES, DWORD, DWORD, HANDLE);
typedef HANDLE (WINAPI *CreateFileA_t)(LPCSTR, DWORD, DWORD, LPSECURITY_ATTRIBUTES, DWORD, DWORD, HANDLE);
static CreateFileW_t g_origCreateFileW;
static CreateFileA_t g_origCreateFileA;

static HANDLE WINAPI hooked_CreateFileW(LPCWSTR a, DWORD b, DWORD c, LPSECURITY_ATTRIBUTES d, DWORD e, DWORD f, HANDLE g)
{
    try_patch_vtable();
    return g_origCreateFileW(a, b, c, d, e, f, g);
}

static HANDLE WINAPI hooked_CreateFileA(LPCSTR a, DWORD b, DWORD c, LPSECURITY_ATTRIBUTES d, DWORD e, DWORD f, HANDLE g)
{
    try_patch_vtable();
    return g_origCreateFileA(a, b, c, d, e, f, g);
}

static void *iat_hook(uint8_t *base, const char *dll, const char *func, void *repl)
{
    IMAGE_NT_HEADERS *nt = nt_headers(base);
    IMAGE_DATA_DIRECTORY dir = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
    if (!dir.VirtualAddress) return NULL;
    IMAGE_IMPORT_DESCRIPTOR *imp = (IMAGE_IMPORT_DESCRIPTOR *)(base + dir.VirtualAddress);
    for (; imp->Name; imp++) {
        if (_stricmp((const char *)(base + imp->Name), dll) != 0) continue;
        IMAGE_THUNK_DATA *names = (IMAGE_THUNK_DATA *)(base + (imp->OriginalFirstThunk ? imp->OriginalFirstThunk : imp->FirstThunk));
        IMAGE_THUNK_DATA *iat = (IMAGE_THUNK_DATA *)(base + imp->FirstThunk);
        for (; names->u1.AddressOfData; names++, iat++) {
            if (IMAGE_SNAP_BY_ORDINAL(names->u1.Ordinal)) continue;
            IMAGE_IMPORT_BY_NAME *ibn = (IMAGE_IMPORT_BY_NAME *)(base + names->u1.AddressOfData);
            if (strcmp((const char *)ibn->Name, func) != 0) continue;
            DWORD old;
            if (!VirtualProtect(&iat->u1.Function, sizeof(void *), PAGE_READWRITE, &old)) return NULL;
            void *orig = (void *)iat->u1.Function;
            iat->u1.Function = (ULONG_PTR)repl;
            VirtualProtect(&iat->u1.Function, sizeof(void *), old, &old);
            return orig;
        }
    }
    return NULL;
}

/* ------------------------------------------------------------------ */
/* Start                                                                */
/* ------------------------------------------------------------------ */

static void init(void)
{
    GetModuleFileNameW(NULL, g_gameDir, MAX_PATH);
    wchar_t *slash = wcsrchr(g_gameDir, L'\\');
    if (slash) *slash = 0;
    open_log();
    logmsg("langhook start, folder gry: %ls", g_gameDir);

    load_real_d3dcompiler();
    logmsg("Systemowy D3DCOMPILER_47: %s", g_real ? "zaladowany" : "BLAD");

    g_base = (uint8_t *)GetModuleHandleW(NULL);
    g_imageSize = nt_headers(g_base)->OptionalHeader.SizeOfImage;

    if (!locate_pak_object()) {
        logmsg("Hook wylaczony — gra dziala normalnie, bez dodatkowych archiwow");
        return;
    }

    try_patch_vtable();   /* gdyby obiekt był już skonstruowany */
    if (!g_vtPatched) {
        g_origCreateFileW = (CreateFileW_t)iat_hook(g_base, "KERNEL32.dll", "CreateFileW", (void *)hooked_CreateFileW);
        g_origCreateFileA = (CreateFileA_t)iat_hook(g_base, "KERNEL32.dll", "CreateFileA", (void *)hooked_CreateFileA);
        logmsg("Hook IAT: CreateFileW %s, CreateFileA %s",
               g_origCreateFileW ? "ok" : "BLAD", g_origCreateFileA ? "ok" : "BLAD");
    }
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(inst);
        init();
    }
    return TRUE;
}
