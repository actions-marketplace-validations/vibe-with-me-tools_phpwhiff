#!/bin/sh
# Writes the formula with the sums of a release:  fill.sh SHA256SUMS > phpwhiff.rb
set -eu
text="$(sed '1,2d' "$(dirname "$0")/phpwhiff.rb")"
for name in macos-arm64 linux-x64 linux-arm64; do
    sum="$(awk -v f="phpwhiff-$name.tar.gz" '$2 == f { print $1 }' "$1")"
    [ -n "$sum" ] || { echo "$1 has no sum for $name" >&2; exit 1; }
    text="$(printf '%s\n' "$text" | sed "s/\"SUM_$name\"/\"$sum\"/")"
done
printf '%s\n' "$text"
