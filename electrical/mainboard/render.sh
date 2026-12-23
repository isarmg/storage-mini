#!/usr/bin/env bash
# Regenerate previews from the saved, real KiCad board, not schematic art.
set -euo pipefail
cd "$(dirname "$0")"
board=SM128-mainboard.kicad_pcb
mkdir -p renders
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
kicad-cli pcb render --width 1376 --height 1376 --side top --zoom .86 --background transparent --output renders/front.png "$board"
kicad-cli pcb render --width 1376 --height 1376 --side bottom --zoom .86 --background transparent --output renders/back.png "$board"
kicad-cli pcb render --width 1376 --height 1376 --side top --zoom .71 --rotate '-45,0,45' --background transparent --output renders/iso.png "$board"
kicad-cli pcb render --width 1376 --height 1376 --side front --zoom .86 --background transparent --output renders/io-face.png "$board"
kicad-cli pcb export svg --mode-single --layers F.Cu,Edge.Cuts --page-size-mode 2 --exclude-drawing-sheet --output "$tmp/top.svg" "$board"
kicad-cli pcb export svg --mode-single --layers B.Cu,Edge.Cuts --page-size-mode 2 --exclude-drawing-sheet --mirror --output "$tmp/bottom.svg" "$board"
for side in top bottom; do
 inkscape "$tmp/$side.svg" --export-type=png --export-filename="renders/$side-copper.png" --export-background="#ffffff" --export-background-opacity=1 --export-width=1376 --export-height=1376
done
