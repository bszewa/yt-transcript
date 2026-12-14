# YT Transcript installer for Windows 10/11 (UNTESTED).
# Uses MSYS2 to provide GTK 4 and libadwaita, the same way GTK apps like Inkscape and GIMP do.
$ErrorActionPreference = "Stop"

$AppId   = "com.bszewa.YtTranscript"
$Repo    = Split-Path -Parent $PSScriptRoot
$Msys    = "C:\msys64"
$Bash    = "$Msys\usr\bin\bash.exe"
$Target  = Join-Path $env:LOCALAPPDATA "YtTranscript"
$Python  = "$Msys\ucrt64\bin\python.exe"
$PythonW = "$Msys\ucrt64\bin\pythonw.exe"

function Step($text) { Write-Host "==> $text" -ForegroundColor Cyan }

Write-Host "WARNING: the Windows version of YT Transcript has not been tested yet." -ForegroundColor Yellow
Write-Host "If something goes wrong, please report it on GitHub (Issues). Thank you!" -ForegroundColor Yellow
Write-Host ""

# 1. MSYS2
if (-not (Test-Path $Bash)) {
    Step "Installing MSYS2 (provides GTK 4 for Windows)..."
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "winget was not found. Install MSYS2 manually from https://www.msys2.org and run this script again."
    }
    winget install --id MSYS2.MSYS2 -e --accept-source-agreements --accept-package-agreements
    if (-not (Test-Path $Bash)) { throw "MSYS2 was not found in $Msys after installation." }
}

# 2. GTK 4, libadwaita and Python inside MSYS2
$env:MSYSTEM = "UCRT64"
$env:CHERE_INVOKING = "1"
Step "Updating MSYS2 (this can take a few minutes the first time)..."
& $Bash -lc "pacman -Syu --noconfirm" | Out-Host
& $Bash -lc "pacman -Syu --noconfirm" | Out-Host   # second pass, required after core updates
Step "Installing GTK 4, libadwaita and Python..."
& $Bash -lc "pacman -S --needed --noconfirm mingw-w64-ucrt-x86_64-python mingw-w64-ucrt-x86_64-python-pip mingw-w64-ucrt-x86_64-python-gobject mingw-w64-ucrt-x86_64-gtk4 mingw-w64-ucrt-x86_64-libadwaita" | Out-Host
if ($LASTEXITCODE -ne 0) { throw "Installing GTK packages failed." }

# 3. Python library
Step "Installing youtube-transcript-api..."
& $Python -m pip install --user --upgrade --break-system-packages -r (Join-Path $Repo "requirements.txt") | Out-Host
if ($LASTEXITCODE -ne 0) { throw "Installing youtube-transcript-api failed." }

# 4. App files
Step "Copying the app to $Target..."
$IconDir = Join-Path $Target "icons\hicolor\scalable\apps"
New-Item -ItemType Directory -Force -Path $IconDir | Out-Null
Copy-Item (Join-Path $Repo "yt_transcript.py") $Target -Force
Copy-Item (Join-Path $Repo "data\$AppId.svg") $IconDir -Force
Copy-Item (Join-Path $Repo "data\$AppId.ico") $Target -Force

# 5. Start Menu shortcut
Step "Creating a Start Menu shortcut..."
$Shortcut = Join-Path ([Environment]::GetFolderPath("Programs")) "YT Transcript.lnk"
$Shell = New-Object -ComObject WScript.Shell
$Link = $Shell.CreateShortcut($Shortcut)
$Link.TargetPath = $PythonW
$Link.Arguments = "`"$Target\yt_transcript.py`""
$Link.WorkingDirectory = $Target
$Link.IconLocation = "$Target\$AppId.ico"
$Link.Description = "Fetch transcripts of YouTube videos"
$Link.Save()

Write-Host ""
Write-Host "Done! Open 'YT Transcript' from the Start Menu." -ForegroundColor Green
