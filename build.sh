#!/bin/sh
# Builds the convert program from src/convert.py and puts it at out/bin/convert.
set -eu
rm -rf out
mkdir -p out/bin
cp src/convert.py out/bin/convert
chmod +x out/bin/convert
