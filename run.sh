#!/bin/sh
# Build the site: regenerates the gallery pages from images/art and
# images/photography, then compiles jemdoc_files/*.jemdoc into HTML at the repo root.
cd "$(dirname "$0")/jemdoc_files" && python3 gallery.py && python3 ../jemdoc -c mysite.conf -o ../ *.jemdoc
