#!/bin/sh
# Builds phpwhiff and packs it with its licences: dist/phpwhiff-NAME.tar.gz
#   tools/package.sh NAME [options of `blood build`]
set -eu
name="$1"; shift
rm -rf "dist/$name"
mkdir -p "dist/$name/phpwhiff"
# An older processor can run it too. In our tests this costs no time.
BLOOD_CPU=generic blood build . -o "dist/$name/phpwhiff/phpwhiff" --release "$@"
cp -R LICENSE README.md licenses "dist/$name/phpwhiff/"
tar -czf "dist/phpwhiff-$name.tar.gz" -C "dist/$name" phpwhiff
ls -l "dist/phpwhiff-$name.tar.gz"
