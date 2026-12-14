<div align="center">

<img src="data/banner.jpg" alt="YT Transcript">

# YT Transcript

**Natywna aplikacja dla Linuksa do transkryptów z YouTube.**
Wklej link, dostań czytelny tekst, skopiuj go jednym kliknięciem.

[English README](README.md)

<img src="data/demo.gif" width="800" alt="YT Transcript w działaniu">

</div>

## Funkcje

- Wklejenie linku od razu pobiera transkrypt
- Czytelne akapity zamiast ściany tekstu: przy zmianie mówiącego (`>>`), po dłuższej pauzie albo co około 120 słów
- Usuwanie `[Muzyka]`, `[Śmiech]`, `♪` i innych opisów dźwięków (opcjonalnie)
- Ponad 30 języków transkryptu z wyszukiwaniem na liście, plus „oryginalny język filmu”
- Automatyczne tłumaczenie przez YouTube, gdy film nie ma napisów w Twoim języku
- Trzy formaty: sam tekst, tekst ze znacznikami czasu, napisy SRT
- Historia 100 ostatnich transkryptów: wczytanie bez ponownego pobierania, usuwanie wpisów
- Interfejs po polsku i angielsku, dobierany do języka systemu

## Platformy

| Platforma | Status | Instalacja |
|---|---|---|
| **Linux** (GNOME, działa też na KDE, Xfce i innych) | ✅ Wspierany | `install.sh` |
| **Windows 10/11** | ⚠️ Nieprzetestowany | `windows/install-windows.bat` |
| **macOS** | 🗓️ Planowany | Homebrew |

Instalator dla Linuksa obsługuje Fedorę 39+, Ubuntu 24.04+, Debiana 13+, Arch Linux (i pochodne) oraz openSUSE Tumbleweed.

## Instalacja

### Linux

```bash
git clone https://github.com/bszewa/yt-transcript.git
cd yt-transcript
./install.sh
```

Aktualizacja: pobierz nową wersję i ponownie uruchom `./install.sh`. Odinstalowanie: `./uninstall.sh` (z `--purge` usuwa też ustawienia i historię).

### Windows (nieprzetestowany)

> [!WARNING]
> **Wersja dla Windowsa nie była jeszcze testowana.** Aplikacja powstaje i jest testowana na Linuksie. Jeśli spróbujesz ją zainstalować na Windowsie, [zgłoś issue](../../issues) i napisz, jak poszło. Zrzut ekranu bardzo pomoże.

Pobierz repozytorium jako ZIP, rozpakuj, wejdź do folderu `windows` i kliknij dwukrotnie `install-windows.bat`. Instalator doinstaluje MSYS2 (dostarcza GTK 4 dla Windowsa) i doda **YT Transcript** do menu Start.

### Planowane sposoby instalacji

Flathub (każda dystrybucja Linuksa), AUR (Arch), Fedora COPR, instalator `.exe` dla Windowsa, Homebrew dla macOS.

## Jak to działa

Aplikacja nie rozpoznaje mowy, tylko pobiera napisy udostępnione przez YouTube, korzystając z biblioteki [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api).Projekt nie jest powiązany z YouTube ani Google.

## Podziękowania

Aplikacja powstała z pomocą [Claude](https://claude.ai) od Anthropic. Transkrypty są pobierane za pomocą biblioteki [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api).

## Licencja

[MIT](LICENSE) © bszewa
