#!/bin/sh
# Installs phpwhiff from its GitHub releases.
#   sh install.sh [--version 0.2.0] [--dir DIRECTORY] [--static]
# It puts one program into ~/.local/bin, or into DIRECTORY, after checking its SHA-256 sum.
set -eu

repo="${PHPWHIFF_REPO:-vibe-with-me-tools/phpwhiff}"
version=latest
dir="${PHPWHIFF_DIR:-$HOME/.local/bin}"
static=""

stop() { printf 'phpwhiff install: %s\n' "$*" >&2; exit 1; }

while [ $# -gt 0 ]; do
    case "$1" in
        --version) [ $# -gt 1 ] || stop "--version needs a number"; version="${2#v}"; shift 2 ;;
        --dir) [ $# -gt 1 ] || stop "--dir needs a folder"; dir="$2"; shift 2 ;;
        --static) static=1; shift ;;
        *) stop "unknown option $1" ;;
    esac
done

case "$(uname -sm)" in
    "Linux x86_64")
        name=linux-x64
        # Alpine and other systems without glibc get the program that needs no libraries.
        if [ -n "$static" ] || ! getconf GNU_LIBC_VERSION >/dev/null 2>&1; then name=linux-x64-static; fi ;;
    "Linux aarch64") name=linux-arm64 ;;
    "Darwin arm64") name=macos-arm64 ;;
    *) stop "there is no ready-made program for $(uname -sm). The README says how to build one." ;;
esac

if [ -n "${PHPWHIFF_URL:-}" ]; then base="$PHPWHIFF_URL"
elif [ "$version" = latest ]; then base="https://github.com/$repo/releases/latest/download"
else base="https://github.com/$repo/releases/download/v$version"; fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
file="phpwhiff-$name.tar.gz"
curl -fsSL "$base/$file" -o "$tmp/$file" || stop "could not download $base/$file"
curl -fsSL "$base/SHA256SUMS" -o "$tmp/SHA256SUMS" || stop "could not download $base/SHA256SUMS"
want="$(awk -v f="$file" '$2 == f { print $1 }' "$tmp/SHA256SUMS")"
[ -n "$want" ] || stop "SHA256SUMS does not list $file"
if command -v sha256sum >/dev/null 2>&1; then have="$(sha256sum "$tmp/$file" | cut -d ' ' -f 1)"
else have="$(shasum -a 256 "$tmp/$file" | cut -d ' ' -f 1)"; fi
[ "$want" = "$have" ] || stop "the download is damaged: its SHA-256 sum is wrong"

tar -xzf "$tmp/$file" -C "$tmp"
mkdir -p "$dir"
cp "$tmp/phpwhiff/phpwhiff" "$dir/.phpwhiff.new"
chmod 755 "$dir/.phpwhiff.new"
mv "$dir/.phpwhiff.new" "$dir/phpwhiff"
"$dir/phpwhiff" --version
case ":$PATH:" in
    *":$dir:"*) ;;
    *) printf 'It is in %s, which is not on your PATH yet.\n' "$dir" ;;
esac
