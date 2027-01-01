#!/bin/sh
# Recompose un projet complet : ./assembler.sh gris-cyan /chemin/de/sortie
set -e
cd "$(dirname "$0")"; mkdir -p "$2"; cp commun/* "$2"/; cp "$1"/* "$2"/; echo "$(ls "$2" | wc -l) fichiers dans $2"
