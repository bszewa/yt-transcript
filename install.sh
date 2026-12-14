#!/usr/bin/env bash
# YT Transcript installer for Linux (current user, no root needed for the app itself).
# Supports Fedora, Ubuntu/Debian, Arch/Manjaro and openSUSE.
set -euo pipefail
cd "$(dirname "$0")"

APP_ID="com.bszewa.YtTranscript"
TARGET="$HOME/.local/share/yt-transcript"
APPS="$HOME/.local/share/applications"
ICONS="$HOME/.local/share/icons/hicolor/scalable/apps"
SYMBOLIC="$HOME/.local/share/icons/hicolor/symbolic/apps"

has_gtk() {
  python3 - <<'EOF' 2>/dev/null
import gi
gi.require_version("Gtk", "4.0"); gi.require_version("Adw", "1")
from gi.repository import Adw
assert (Adw.MAJOR_VERSION, Adw.MINOR_VERSION) >= (1, 4)
EOF
}

install_system_deps() {
  echo "Installing system packages (GTK 4, libadwaita, PyGObject). Your password may be required."
  if command -v dnf >/dev/null; then
    sudo dnf install -y python3-gobject gtk4 libadwaita
  elif command -v apt-get >/dev/null; then
    sudo apt-get update
    sudo apt-get install -y python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 python3-venv
  elif command -v pacman >/dev/null; then
    sudo pacman -S --needed --noconfirm python-gobject gtk4 libadwaita
  elif command -v zypper >/dev/null; then
    sudo zypper install -y python3-gobject typelib-1_0-Gtk-4_0 typelib-1_0-Adw-1
  else
    echo "Unknown distribution. Please install GTK 4, libadwaita (1.4+) and PyGObject manually."
    exit 1
  fi
}

# Remove versions 0.4 and older (named "YT Transkrypt"). Settings and history are migrated by the app.
rm -f "$HOME/.local/share/applications/pl.bszewa.YtTranskrypt.desktop" \
      "$HOME/.local/share/icons/hicolor/scalable/apps/pl.bszewa.YtTranskrypt.svg"
rm -rf "$HOME/.local/share/yt-transkrypt/venv" "$HOME/.local/share/yt-transkrypt/yt_transkrypt_app.py"

echo "==> Checking GTK 4 and libadwaita…"
if ! has_gtk; then
  install_system_deps
  if ! has_gtk; then
    echo "Error: libadwaita 1.4 or newer is required (e.g. Fedora 39+, Ubuntu 24.04+, Debian 13+)."
    exit 1
  fi
fi

echo "==> Creating a private Python environment…"
mkdir -p "$TARGET"
# The venv sees the system PyGObject, and keeps youtube-transcript-api separate from the system.
if ! python3 -m venv --system-site-packages "$TARGET/venv" 2>/dev/null; then
  if command -v apt-get >/dev/null; then
    sudo apt-get install -y python3-venv
    python3 -m venv --system-site-packages "$TARGET/venv"
  else
    echo "Error: could not create a Python virtual environment."; exit 1
  fi
fi
"$TARGET/venv/bin/python" -m pip install --quiet --upgrade pip
"$TARGET/venv/bin/python" -m pip install --quiet --upgrade -r requirements.txt

echo "==> Installing the app…"
mkdir -p "$APPS" "$ICONS" "$SYMBOLIC"
install -m 755 yt_transcript.py "$TARGET/yt_transcript.py"
install -m 644 "data/$APP_ID.svg" "$ICONS/$APP_ID.svg"
install -m 644 "data/$APP_ID-symbolic.svg" "$SYMBOLIC/$APP_ID-symbolic.svg"

cat > "$APPS/$APP_ID.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=YT Transcript
Comment=Fetch transcripts of YouTube videos
Comment[pl]=Pobieranie transkryptów filmów z YouTube
Exec="$TARGET/venv/bin/python" "$TARGET/yt_transcript.py"
Icon=$APP_ID
Terminal=false
Categories=Utility;AudioVideo;
Keywords=youtube;transcript;subtitles;captions;transkrypt;napisy;
StartupNotify=true
StartupWMClass=$APP_ID
EOF

update-desktop-database "$APPS" 2>/dev/null || true
gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" 2>/dev/null || true

echo
echo "Done! Open \"YT Transcript\" from your app menu."
echo "(If the icon doesn't show up right away, log out and back in.)"
echo "To update later: download the new version and run ./install.sh again."
