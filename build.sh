#!/bin/sh
# Builds the program into out/.
set -eu
rm -rf out
mkdir -p out/bin
cp src/convert.py out/bin/convert
chmod +x out/bin/convert
