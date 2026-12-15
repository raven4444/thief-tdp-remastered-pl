#!/usr/bin/env bash
# Filmy The Tarnished Mirror z polskimi napisami: instalacja / przywracanie oryginałów.
# Linux / Steam Deck (Proton). Uruchom z folderu gry albo podaj jego ścieżkę.

# uruchomiony dwuklikiem bez terminala -> otwórz w terminalu
if [ ! -t 0 ] && [ -z "$FTP_IN_TERM" ]; then
    export FTP_IN_TERM=1
    for t in konsole gnome-terminal xfce4-terminal kgx x-terminal-emulator xterm; do
        command -v "$t" >/dev/null 2>&1 || continue
        case $t in
            gnome-terminal|kgx) exec "$t" -- bash "$0" "$@" ;;
            *) exec "$t" -e bash "$0" "$@" ;;
        esac
    done
fi

set -u
BASE="${FTP_BASE:-https://github.com/raven4444/thief-tdp-remastered-pl/releases/download/filmy-ttm}"  # FTP_BASE tylko do testów
ZIP='thief-ttm-filmy-pl.zip'
FILMS='b21 b22 b23 b24 cs24 intro'
EXE='Thief1Remastered.exe'
GAMEDIR_NAME='Thief The Dark Project Remastered'
MARK='filmy-ttm-pl.txt'   # znacznik: polskie filmy wgrane

pause() { echo; read -r -p 'Naciśnij Enter, aby zamknąć...' _; }
die() { echo; echo "BŁĄD: $*"; return 1; }

find_game() {
    local d libs l p
    d=$(cd "$(dirname "$0")" && pwd)
    [ -f "$d/$EXE" ] && { echo "$d"; return; }
    libs=""
    for v in "$HOME/.local/share/Steam/steamapps/libraryfolders.vdf" \
             "$HOME/.steam/steam/steamapps/libraryfolders.vdf" \
             "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/libraryfolders.vdf"; do
        [ -f "$v" ] && libs="$libs
$(sed -n 's/.*"path"[[:space:]]*"\([^"]*\)".*/\1/p' "$v")"
    done
    while IFS= read -r l; do
        [ -n "$l" ] || continue
        p="$l/steamapps/common/$GAMEDIR_NAME"
        [ -f "$p/$EXE" ] && { echo "$p"; return; }
    done <<< "$libs"
    while true; do
        read -r -p 'Podaj folder gry (ten z Thief1Remastered.exe), Enter = wyjście: ' p >&2
        [ -z "$p" ] && return 1
        p="${p%/}"; p="${p#\"}"; p="${p%\"}"
        [ -f "$p/$EXE" ] && { echo "$p"; return; }
        echo 'W tym folderze nie ma Thief1Remastered.exe.' >&2
    done
}

get_file() {
    if command -v curl >/dev/null 2>&1; then
        curl -fL --progress-bar -o "$2" "$1"
    elif command -v wget >/dev/null 2>&1; then
        wget -q --show-progress -O "$2" "$1"
    else
        die 'Brak curl i wget.'
    fi
}

unpack() {
    if command -v unzip >/dev/null 2>&1; then
        unzip -q -o "$1" -d "$2"
    elif command -v python3 >/dev/null 2>&1; then
        python3 -m zipfile -e "$1" "$2"
    elif command -v bsdtar >/dev/null 2>&1; then
        mkdir -p "$2" && bsdtar -xf "$1" -C "$2"
    else
        die 'Brak unzip, bsdtar i python3 do rozpakowania zipa.'
    fi
}

sha() {
    if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1
    else shasum -a 256 "$1" | cut -d' ' -f1; fi
}

game_running() {
    if pgrep -f "$EXE" >/dev/null 2>&1; then
        echo 'Gra jest uruchomiona. Zamknij ją i spróbuj ponownie.'
        return 0
    fi
    return 1
}

install_films() {
    local game=$1 mv bk tmp z want got src same f n part
    mv="$game/movies/thief-ttm"; bk="$mv/oryginalne"
    [ -d "$mv" ] || { die "Brak folderu $mv - czy gra jest kompletna?"; return 1; }
    tmp=$(mktemp -d) || return 1
    (
        set -e
        echo 'Pobieram filmy (ok. 180 MB)...'
        z="$tmp/$ZIP"
        get_file "$BASE/$ZIP" "$z"
        get_file "$BASE/$ZIP.sha256" "$z.sha256"
        want=$(cut -d' ' -f1 < "$z.sha256" | tr -d '\r\n' | tr 'A-F' 'a-f')
        got=$(sha "$z")
        [ "$want" = "$got" ] || { die 'Pobrany plik jest uszkodzony (zła suma kontrolna). Spróbuj ponownie.'; exit 1; }
        echo 'Rozpakowuję...'
        unpack "$z" "$tmp/x"
        src="$tmp/x/movies/thief-ttm"
        if [ ! -d "$bk" ]; then
            same=1
            for f in $FILMS; do
                if [ ! -f "$mv/$f.webm" ] || [ "$(stat -c %s "$mv/$f.webm")" != "$(stat -c %s "$src/$f.webm")" ]; then same=0; fi
            done
            if [ $same = 1 ]; then
                echo 'W grze są już polskie filmy - brak oryginałów do skopiowania.'
                echo 'Oryginały przywrócisz w Steamie: Właściwości - Zainstalowane pliki - Sprawdź spójność plików.'
            else
                part="$bk.tmp"; rm -rf "$part"; mkdir "$part"
                for f in $FILMS; do
                    for n in "$f.webm" "${f}_pl.srt"; do
                        [ -f "$mv/$n" ] && cp -p "$mv/$n" "$part/"
                    done
                done
                mv "$part" "$bk"
                echo "Kopia oryginałów: $bk"
            fi
        fi
        cp -f "$src"/* "$mv/"
        echo 'Filmy z polskim tekstem w obrazie (filmy-ttm-pl). Oryginaly: podfolder oryginalne albo weryfikacja plikow w Steam.' > "$mv/$MARK"
        echo 'Gotowe: zainstalowano filmy z polskimi napisami.'
    )
    local rc=$?
    rm -rf "$tmp"
    return $rc
}

restore_films() {
    local game=$1 mv bk f
    mv="$game/movies/thief-ttm"; bk="$mv/oryginalne"
    for f in $FILMS; do rm -f "$mv/${f}_pl.srt"; done
    rm -f "$mv/$MARK"
    cp -pf "$bk"/* "$mv/" && rm -rf "$bk" && echo 'Gotowe: przywrócono oryginalne filmy.'
}

echo '== Filmy The Tarnished Mirror z polskimi napisami =='
if game=$(find_game); then
    echo "Folder gry: $game"
    bk="$game/movies/thief-ttm/oryginalne"
    while true; do
        echo
        if [ -d "$bk" ]; then
            echo 'Polskie filmy są zainstalowane (jest kopia oryginałów).'
            echo '  [1] Przywróć oryginalne filmy'
            echo '  [2] Pobierz i zainstaluj ponownie (np. po aktualizacji spolszczenia)'
        elif [ -f "$game/movies/thief-ttm/$MARK" ]; then
            echo 'Polskie filmy są zainstalowane, ale bez kopii oryginałów.'
            echo 'Oryginały przywrócisz w Steamie: Właściwości - Zainstalowane pliki - Sprawdź spójność plików.'
            echo '  [1] Pobierz i zainstaluj ponownie'
        else
            echo 'Polskie filmy nie są zainstalowane.'
            echo '  [1] Pobierz i zainstaluj filmy z polskimi napisami'
        fi
        echo '  [0] Wyjście'
        read -r -p 'Wybierz: ' c
        case "$c" in
            0|'') break ;;
        esac
        game_running && continue
        if [ "$c" = 1 ] && [ -d "$bk" ]; then restore_films "$game"
        elif [ "$c" = 1 ] || { [ "$c" = 2 ] && [ -d "$bk" ]; }; then install_films "$game"
        else echo 'Nieznany wybór.'; fi
    done
fi
pause
