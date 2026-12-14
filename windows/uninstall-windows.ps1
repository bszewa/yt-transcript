# Removes YT Transcript from Windows. MSYS2 is left installed, since other apps may use it.
$Target = Join-Path $env:LOCALAPPDATA "YtTranscript"
$Shortcut = Join-Path ([Environment]::GetFolderPath("Programs")) "YT Transcript.lnk"
Remove-Item -Recurse -Force $Target -ErrorAction SilentlyContinue
Remove-Item -Force $Shortcut -ErrorAction SilentlyContinue
Write-Host "YT Transcript removed. Settings and history are in $env:LOCALAPPDATA\yt-transcript"
Write-Host "To remove MSYS2 too, uninstall it from Settings > Apps."
