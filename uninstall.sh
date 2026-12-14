#!/usr/bin/env bash
# Removes YT Transcript. Your settings and history are kept unless you pass --purge.
set -euo pipefail
APP_ID="com.bszewa.YtTranscript"
rm -rf "$HOME/.local/share/yt-transcript/venv" "$HOME/.local/share/yt-transcript/yt_transcript.py"
rm -f "$HOME/.local/share/applications/$APP_ID.desktop"
rm -f "$HOME/.local/share/icons/hicolor/scalable/apps/$APP_ID.svg" \
      "$HOME/.local/share/icons/hicolor/symbolic/apps/$APP_ID-symbolic.svg"
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
if [[ "${1:-}" == "--purge" ]]; then
  rm -rf "$HOME/.local/share/yt-transcript" "${XDG_CONFIG_HOME:-$HOME/.config}/yt-transcript"
  echo "YT Transcript removed, including settings and history."
else
  echo "YT Transcript removed. Settings and history were kept (use --purge to delete them too)."
fi
