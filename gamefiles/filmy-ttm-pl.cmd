<# : batch
@echo off
rem Filmy The Tarnished Mirror z polskimi napisami: instalacja / przywracanie oryginałów.
rem Uruchom dwuklikiem. Właściwy skrypt (PowerShell) jest poniżej.
chcp 65001 >nul
set "FTP_DIR=%~dp0"
set "FTP_SELF=%~f0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "iex ([IO.File]::ReadAllText($env:FTP_SELF, [Text.Encoding]::UTF8))"
echo.
pause
exit /b
#>

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$Base  = 'https://github.com/raven4444/thief-tdp-remastered-pl/releases/download/filmy-ttm'
if ($env:FTP_BASE) { $Base = $env:FTP_BASE }   # tylko do testów
$Zip   = 'thief-ttm-filmy-pl.zip'
$Films = 'b21', 'b22', 'b23', 'b24', 'cs24', 'intro'
$Exe   = 'Thief1Remastered.exe'
$Mark  = 'filmy-ttm-pl.txt'   # znacznik: polskie filmy wgrane

function Find-Game {
    $d = $env:FTP_DIR
    if ($d -and (Test-Path -LiteralPath (Join-Path $d $Exe))) { return $d.TrimEnd('\') }
    $libs = @()
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
    if ($steam) {
        $libs += $steam
        $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf) {
            foreach ($m in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw), '"path"\s+"([^"]+)"')) {
                $libs += $m.Groups[1].Value -replace '\\\\', '\'
            }
        }
    }
    foreach ($l in $libs) {
        $g = Join-Path $l 'steamapps\common\Thief The Dark Project Remastered'
        if (Test-Path -LiteralPath (Join-Path $g $Exe)) { return $g }
    }
    while ($true) {
        $p = Read-Host 'Podaj folder gry (ten z Thief1Remastered.exe), Enter = wyjście'
        if (-not $p) { return $null }
        $p = $p.Trim().Trim('"')
        if (Test-Path -LiteralPath (Join-Path $p $Exe)) { return $p }
        Write-Host 'W tym folderze nie ma Thief1Remastered.exe.'
    }
}

function Get-File($url, $out) {
    $curl = Get-Command curl.exe -ErrorAction SilentlyContinue
    if ($curl) {
        & $curl.Source -fL --progress-bar -o $out $url
        if ($LASTEXITCODE) { throw "Nie udało się pobrać: $url" }
    } else {
        (New-Object Net.WebClient).DownloadFile($url, $out)
    }
}

function Test-GameRunning {
    if (Get-Process -Name 'Thief1Remastered' -ErrorAction SilentlyContinue) {
        Write-Host 'Gra jest uruchomiona. Zamknij ją i spróbuj ponownie.'
        return $true
    }
    return $false
}

function Install-Films($game) {
    $mv = Join-Path $game 'movies\thief-ttm'
    $bk = Join-Path $mv 'oryginalne'
    if (-not (Test-Path -LiteralPath $mv)) { throw "Brak folderu $mv - czy gra jest kompletna?" }
    $tmp = Join-Path $env:TEMP ('filmy-ttm-' + [guid]::NewGuid())
    New-Item -ItemType Directory $tmp | Out-Null
    try {
        Write-Host 'Pobieram filmy (ok. 180 MB)...'
        $z = Join-Path $tmp $Zip
        Get-File "$Base/$Zip" $z
        Get-File "$Base/$Zip.sha256" "$z.sha256"
        $want = ((Get-Content -LiteralPath "$z.sha256" -Raw).Trim() -split '\s+')[0].ToLower()
        $got = (Get-FileHash -LiteralPath $z -Algorithm SHA256).Hash.ToLower()
        if ($want -ne $got) { throw 'Pobrany plik jest uszkodzony (zła suma kontrolna). Spróbuj ponownie.' }
        Write-Host 'Rozpakowuję...'
        $x = Join-Path $tmp 'x'
        Expand-Archive -LiteralPath $z -DestinationPath $x -Force
        $src = Join-Path $x 'movies\thief-ttm'

        if (-not (Test-Path -LiteralPath $bk)) {
            # kopia oryginałów; jeśli w grze już są polskie filmy (ten sam rozmiar), nie ma czego kopiować
            $same = $true
            foreach ($f in $Films) {
                $a = Get-Item -LiteralPath (Join-Path $mv "$f.webm") -ErrorAction SilentlyContinue
                $b = Get-Item -LiteralPath (Join-Path $src "$f.webm")
                if (-not $a -or $a.Length -ne $b.Length) { $same = $false }
            }
            if ($same) {
                Write-Host 'W grze są już polskie filmy - brak oryginałów do skopiowania.'
                Write-Host 'Oryginały przywrócisz w Steamie: Właściwości - Zainstalowane pliki - Sprawdź spójność plików.'
            } else {
                $part = "$bk.tmp"
                if (Test-Path -LiteralPath $part) { Remove-Item -LiteralPath $part -Recurse -Force }
                New-Item -ItemType Directory $part | Out-Null
                foreach ($f in $Films) {
                    foreach ($n in "$f.webm", "${f}_pl.srt") {
                        $p = Join-Path $mv $n
                        if (Test-Path -LiteralPath $p) { Copy-Item -LiteralPath $p -Destination $part }
                    }
                }
                Rename-Item -LiteralPath $part -NewName 'oryginalne'
                Write-Host "Kopia oryginałów: $bk"
            }
        }
        Copy-Item -Path (Join-Path $src '*') -Destination $mv -Force
        Set-Content -LiteralPath (Join-Path $mv $Mark) -Value 'Filmy z polskim tekstem w obrazie (filmy-ttm-pl). Oryginaly: podfolder oryginalne albo weryfikacja plikow w Steam.'
        Write-Host 'Gotowe: zainstalowano filmy z polskimi napisami.'
    } finally {
        Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
    }
}

function Restore-Films($game) {
    $mv = Join-Path $game 'movies\thief-ttm'
    $bk = Join-Path $mv 'oryginalne'
    foreach ($f in $Films) { Remove-Item -LiteralPath (Join-Path $mv "${f}_pl.srt") -ErrorAction SilentlyContinue }
    Remove-Item -LiteralPath (Join-Path $mv $Mark) -ErrorAction SilentlyContinue
    Copy-Item -Path (Join-Path $bk '*') -Destination $mv -Force
    Remove-Item -LiteralPath $bk -Recurse -Force
    Write-Host 'Gotowe: przywrócono oryginalne filmy.'
}

Write-Host '== Filmy The Tarnished Mirror z polskimi napisami =='
try {
    $game = Find-Game
    if ($game) {
        Write-Host "Folder gry: $game"
        $bk = Join-Path $game 'movies\thief-ttm\oryginalne'
        while ($true) {
            Write-Host ''
            if (Test-Path -LiteralPath $bk) {
                Write-Host 'Polskie filmy są zainstalowane (jest kopia oryginałów).'
                Write-Host '  [1] Przywróć oryginalne filmy'
                Write-Host '  [2] Pobierz i zainstaluj ponownie (np. po aktualizacji spolszczenia)'
            } elseif (Test-Path -LiteralPath (Join-Path $game "movies\thief-ttm\$Mark")) {
                Write-Host 'Polskie filmy są zainstalowane, ale bez kopii oryginałów.'
                Write-Host 'Oryginały przywrócisz w Steamie: Właściwości - Zainstalowane pliki - Sprawdź spójność plików.'
                Write-Host '  [1] Pobierz i zainstaluj ponownie'
            } else {
                Write-Host 'Polskie filmy nie są zainstalowane.'
                Write-Host '  [1] Pobierz i zainstaluj filmy z polskimi napisami'
            }
            Write-Host '  [0] Wyjście'
            $c = Read-Host 'Wybierz'
            if ($c -eq '0' -or $c -eq '') { break }
            if (Test-GameRunning) { continue }
            if ($c -eq '1' -and (Test-Path -LiteralPath $bk)) { Restore-Films $game }
            elseif ($c -eq '1' -or ($c -eq '2' -and (Test-Path -LiteralPath $bk))) { Install-Films $game }
            else { Write-Host 'Nieznany wybór.' }
        }
    }
} catch {
    Write-Host ''
    Write-Host "BŁĄD: $($_.Exception.Message)"
}
