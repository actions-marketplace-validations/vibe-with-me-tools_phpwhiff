#!/bin/bash
# Checks and fixes the PHP of PHP_CodeSniffer and WordPressCS with both programs, and fails when one message or one
# fixed file differs.
#   tools/ci-compare.sh BINARY FOLDER     needs PHP and Composer; installs the originals in FOLDER
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; whiff="$(realpath "$1")"
mkdir -p "$2"; cd "$2"
if [ ! -d vendor ]; then
    composer init --no-interaction --name=phpwhiff/compare --quiet
    composer config allow-plugins.dealerdirect/phpcodesniffer-composer-installer true
    composer require --no-interaction --quiet squizlabs/php_codesniffer:3.13.6 wp-coding-standards/wpcs:3.4.1 \
        phpcsstandards/phpcsextra:1.5.1 phpcsstandards/phpcsutils:1.2.4
fi
find vendor -name '*.php' -not -path '*/composer/*' -not -name '*UnitTest*' | sort > files.txt
for standard in PSR12 WordPress; do
    python3 -I "$here/compare.py" --phpcs vendor/squizlabs/php_codesniffer --whiff "$whiff" \
        --standard "$standard" --list files.txt | tee "result-$standard.txt"
    # A run that saw no messages at all has compared nothing.
    if grep -q ' 0 messages' "result-$standard.txt"; then exit 1; fi
    grep -q '^ *0 files differ' "result-$standard.txt"
    grep -q '^ *0 files could not be compared' "result-$standard.txt"
    python3 -I "$here/compare_fix.py" --phpcs vendor/squizlabs/php_codesniffer --whiff "$whiff" \
        --standard "$standard" --list files.txt | tee "fixed-$standard.txt"
    grep -q 'the same text' "fixed-$standard.txt"
    if grep -Eq 'different|only phpwhiff|only phpcbf' "fixed-$standard.txt"; then exit 1; fi
done
# This needs the `stat` of Linux.
if stat -c %a . > /dev/null 2>&1; then bash "$here/fixing.sh" vendor/squizlabs/php_codesniffer "$whiff"; fi
