#!/usr/bin/env bash
# Evita que la pantalla se ponga en negro (xset s) mientras algún reproductor
# MPRIS (Firefox/YouTube, mpv, Spotify...) esté en estado "Playing".
while sleep 20; do
	for svc in $(busctl --user list --no-legend 2>/dev/null | awk '$1 ~ /^org\.mpris\.MediaPlayer2\./ {print $1}'); do
		st=$(busctl --user get-property "$svc" /org/mpris/MediaPlayer2 org.mpris.MediaPlayer2.Player PlaybackStatus 2>/dev/null)
		if [[ $st == *'"Playing"'* ]]; then
			xset s reset
			break
		fi
	done
done
