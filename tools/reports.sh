#!/bin/bash
# Compare every report, byte for byte, between PHP_CodeSniffer and phpwhiff.
#   tools/reports.sh PHPCS_DIR BINARY FILE...
#   STANDARDS="WordPress" tools/reports.sh ... for other standards than PSR1 and PSR12
phpcs="$1/bin/phpcs"; whiff="$2"; shift 2
tmp=$(mktemp -d)
clean() { sed -E 's/^Time: .*$/Time/'; }
try() { # name, arguments of both tools
    local name="$1"; shift
    php "$phpcs" "$@" </dev/null | clean > "$tmp/a"; "$whiff" "$@" </dev/null | clean > "$tmp/b"
    if cmp -s "$tmp/a" "$tmp/b"; then echo "same    $name ($(wc -c < "$tmp/a") bytes)"; else echo "DIFFERS $name"; diff "$tmp/a" "$tmp/b" | head -"${LINES_SHOWN:-12}"; fi
}
for std in ${STANDARDS:-PSR1 PSR12}; do
    for kind in full summary source json checkstyle junit csv emacs; do
        try "$std $kind" --standard=$std --report=$kind "$@"
        try "$std $kind -s" --standard=$std --report=$kind -s "$@"
    done
done
try "colors" --standard=PSR12 --colors "$@"
try "colors -s wide" --standard=PSR12 --colors -s --report-width=150 "$@"
try "summary colors" --standard=PSR12 --colors --report=summary "$@"
try "source colors" --standard=PSR12 --colors --report=source "$@"
try "errors only" --standard=PSR12 -n "$@"
try "severity" --standard=PSR12 --severity=6 "$@"
try "some rules" --standard=PSR12 --sniffs=PSR12.Classes.ClosingBrace,Generic.Files.LineLength "$@"
try "without rules" --standard=PSR12 --exclude=PSR12.Classes.ClosingBrace,Generic.Files.LineLength "$@"
try "tab width" --standard=PSR12 --tab-width=8 "$@"
try "no annotations" --standard=PSR12 --ignore-annotations "$@"
rm -r "$tmp"
