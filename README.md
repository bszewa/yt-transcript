<div align="center">

<img src="data/banner.jpg" alt="YT Transcript: clean, readable YouTube transcripts. A native app for Linux.">

# YT Transcript

**A native Linux desktop app for YouTube transcripts.**
Paste a link, get clean, readable text, copy it with one click.

![Platform: Linux](https://img.shields.io/badge/platform-Linux-FCC624?logo=linux&logoColor=black)
![GTK 4 + libadwaita](https://img.shields.io/badge/GTK%204-libadwaita-4A86CF?logo=gnome&logoColor=white)
![Windows: untested](https://img.shields.io/badge/Windows-untested-lightgrey?logo=windows&logoColor=white)
![Python 3.10+](https://img.shields.io/badge/python-3.10+-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

[Polska wersja README](README.pl.md)

<img src="data/demo.gif" width="800" alt="YT Transcript in action: pasting a link, copying the transcript, opening the history and preferences">

</div>

## Why YT Transcript?

Most YouTube transcript tools are websites full of ads, browser extensions, or command line scripts. YT Transcript is a real desktop app built with GTK 4 and libadwaita, so it looks and feels at home on GNOME and follows your system's light or dark theme. No account, no API key, no tracking: it runs on your computer and talks only to YouTube.

## Features

- **Paste and go:** pasting a link fetches the transcript automatically
- **Readable text, not a wall of words:** paragraphs on speaker changes (`>>`), longer pauses, or about every 120 words
- **Clean output:** removes `[Music]`, `[Laughter]`, `♪` and other sound descriptions (optional)
- **30+ transcript languages** with a searchable list, plus "original video language"
- **Automatic translation** through YouTube when a video has no subtitles in your language
- **Three formats:** plain text, text with timestamps, SRT subtitles
- **History** of the last 100 transcripts: reopen instantly without downloading again, delete single entries or everything
- **Follows your system language:** the interface is available in English and Polish, and the transcript language defaults to your system language
- **Supports every link type:** `youtube.com/watch`, `youtu.be`, `/shorts/`, `/live/`, `/embed/`, or a bare video ID
- Keyboard shortcuts: `Ctrl+,` preferences, `Ctrl+Q` quit

## Platforms

| Platform | Status | How to install |
|---|---|---|
| **Linux** (GNOME, also works on KDE, Xfce and others) | ✅ Supported | `install.sh` |
| **Windows 10/11** | ⚠️ Untested | `windows/install-windows.bat` |
| **macOS** | 🗓️ Planned | Homebrew |

### Supported Linux distributions

`install.sh` installs the system packages it needs on:

| Distribution | Minimum version |
|---|---|
| Fedora | 39+ |
| Ubuntu | 24.04+ |
| Debian | 13+ |
| Arch Linux, Manjaro, EndeavourOS | current |
| openSUSE | Tumbleweed |

Other distributions work too, as long as GTK 4, libadwaita 1.4+ and PyGObject are installed.

## Installation

### Linux

```bash
git clone https://github.com/YOUR_USERNAME/yt-transcript.git
cd yt-transcript
./install.sh
```

The installer:
1. installs GTK 4, libadwaita and PyGObject with your package manager if they are missing (this is the only step that asks for your password),
2. creates a private Python environment in `~/.local/share/yt-transcript`, so nothing is added to your system Python,
3. adds the app and its icon to your application menu.

**Update:** download the new version and run `./install.sh` again.
**Uninstall:** `./uninstall.sh` (add `--purge` to also delete settings and history).

### Windows (untested)

> [!WARNING]
> **The Windows version has not been tested yet.** The app is developed and tested on Linux. GTK 4 apps run on Windows, but nobody has checked yet whether YT Transcript installs and works correctly there, or what it looks like. If you try it, please [open an issue](../../issues) and tell us how it went, a screenshot would be great. Help with testing is very welcome!

1. Download the repository as a ZIP (green **Code** button, then **Download ZIP**) and unzip it.
2. Open the `windows` folder and double-click `install-windows.bat`.

The installer sets up [MSYS2](https://www.msys2.org), which provides GTK 4 for Windows (the same approach used by apps like Inkscape and GIMP), then adds **YT Transcript** to the Start Menu. The first installation downloads several hundred MB and can take a few minutes.

**Uninstall:** run `windows/uninstall-windows.ps1`.

### Planned installation methods

| Method | Platform | Status |
|---|---|---|
| [Flathub](https://flathub.org) (Flatpak) | Any Linux distribution | 🗓️ Planned, top priority |
| AUR package | Arch Linux | 🗓️ Planned |
| Fedora COPR (RPM) | Fedora | 🗓️ Planned |
| Windows installer (`.exe`) | Windows | 🗓️ Planned |
| Homebrew | macOS | 🗓️ Planned |

### Run from source

```bash
pip install -r requirements.txt
python3 yt_transcript.py
```

## How it works

YT Transcript doesn't do speech recognition. It downloads the subtitles YouTube already provides, either added by the creator or generated automatically, using the excellent [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) library. If a video has no subtitles at all, there is no transcript to show.

YouTube may temporarily block an IP address that sends many requests. Home connections rarely hit this limit; servers and cloud machines hit it much more often.

## Roadmap

- [ ] Flathub release
- [ ] Playlists: fetch every video of a playlist at once
- [ ] Search in history
- [ ] More export formats: WebVTT, JSON, Markdown
- [ ] Proxy settings for users affected by IP blocks
- [ ] More interface translations

## Translating the interface

All interface text lives in the `STRINGS` dictionary at the top of `yt_transcript.py`. To add a language, copy the `"en"` dictionary, translate the values and add the language to `UI_LANGUAGES`. Pull requests are welcome!

## Privacy

Settings and history are stored only on your computer (`~/.config/yt-transcript` and `~/.local/share/yt-transcript` on Linux, `%LOCALAPPDATA%` on Windows). The app connects only to YouTube.

## Disclaimer

This project uses an unofficial library and is not affiliated with YouTube or Google. Please respect YouTube's Terms of Service and the rights of content creators.

## License

[MIT](LICENSE) © bszewa
