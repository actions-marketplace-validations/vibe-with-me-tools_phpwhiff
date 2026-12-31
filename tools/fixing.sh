#!/bin/bash
# Fix a small made-up project with phpcbf and with `phpwhiff --fix`, called in different ways, and compare the output,
# the exit codes and every file. Then check that a file that can't be fixed or written stays as it was.
#   tools/fixing.sh PHPCS_DIR BINARY
phpcbf="$(realpath "$1")/bin/phpcbf"; whiff="$(realpath "$2")"
tmp=$(mktemp -d); mkdir -p "$tmp/start/src/deep" "$tmp/start/tests"; cd "$tmp/start" || exit 1
bad='<?php\nclass thing{\n    function Run_it( $a,$b=1 ){\n\tif($a){ return true ; }\n    }\n}\n'
for f in src/bad.php src/deep/worse.php tests/ThingTest.php src/old.inc src/page.phtml; do printf "$bad" > $f; done
printf '<?php\n\nnamespace App;\n\nclass Good\n{\n}\n' > src/Good.php; printf '<?php\n// %0130d\n$a = 1;\n' 1 > src/long.php
printf '<?php\n// phpcs:ignoreFile\nclass a{}\n' > src/skip.php; printf '<?php\r\n$a=(int)TRUE;\r\n' > src/dos.php; : > src/empty.php
printf '<?php\n$a=1; // phpcs:ignore\n// phpcs:disable PSR12.Operators\n$b=2;\n// phpcs:enable\n$c=3;\n' > src/notes.php
printf '<?php\nif ($a) {\n$b=1;' > src/broken.php; chmod 755 src/bad.php; ln -s bad.php src/lnk.php
cat > two.xml <<'X'
<ruleset name="Two"><file>src/bad.php</file><file>src/dos.php</file><rule ref="PSR12"><exclude name="PSR12.Operators"/></rule>
<rule ref="Generic.PHP.LowerCaseConstant" phpcs-only="true"/><rule ref="Generic.Formatting.SpaceAfterCast" phpcbf-only="true"/></ruleset>
X
same=0; differ=0
# The two name the files in another order. phpcbf also calls a file that a link leads to by the name it meets first,
# which depends on the disk; phpwhiff takes its own name.
clean() { sed -E -e 's/^Time: .*$/Time/' -e 's#src/lnk\.php#src/bad.php#' -e 's/^\S* *([0-9]+ \/ [0-9]+ \([0-9]+%\))$/\1/' | sort; }
try() {
    rm -rf "$tmp/p" "$tmp/a"; cp -a "$tmp/start" "$tmp/p"; cd "$tmp/p"
    php "$phpcbf" "$@" < "${INPUT:-/dev/null}" 2>/dev/null > "$tmp/o"; local x=$?; clean < "$tmp/o" > "$tmp/ao"
    cd "$tmp"; mv p a; cp -a start p; cd p
    "$whiff" --fix "$@" < "${INPUT:-/dev/null}" 2>/dev/null > "$tmp/o"; local y=$?; clean < "$tmp/o" > "$tmp/bo"
    if [ -e "$tmp/a/src/lnk.php.fixed" ]; then mv "$tmp/a/src/lnk.php.fixed" "$tmp/a/src/bad.php.fixed"; fi
    if [ $x = 3 ] && [ $y = 3 ]; then : > "$tmp/ao"; : > "$tmp/bo"; fi
    if [ $x = $y ] && cmp -s "$tmp/ao" "$tmp/bo" && diff -r "$tmp/a" "$tmp/p" > /dev/null &&
        [ "$(cd "$tmp/a"; stat -c '%n %a %F' src/*)" = "$(stat -c '%n %a %F' src/*)" ]; then same=$((same+1))
    else differ=$((differ+1)); echo "DIFFERS  exit $x and $y: $*"; diff "$tmp/ao" "$tmp/bo" | head -10; diff -r "$tmp/a" "$tmp/p" | head -10; fi
}
P=--standard=PSR12
try $P .; try $P src; try $P src/Good.php; try $P src/bad.php; try $P src/long.php; try $P src/skip.php; try $P src/empty.php; try $P src/dos.php
try $P src/notes.php; try $P --ignore-annotations src/notes.php; try $P src/broken.php; try $P src/lnk.php; try $P -l src; try $P --ignore='*/deep/*' .
try $P -p src; try $P -q src; try $P -n src; try $P --suffix=.fixed src; try $P --suffix=.fixed src/Good.php; try $P --extensions=inc,phtml src
try $P --sniffs=PSR12.Classes.ClosingBrace,Generic.WhiteSpace.DisallowTabIndent src; try $P --exclude=PSR12.Operators.OperatorSpacing src
try $P --tab-width=8 src; try $P --parallel=2 .; try $P --basepath=. src; try $P --severity=6 src; try $P --report=json src; try $P --colors src/bad.php
try --standard=two.xml; try --standard=two.xml src; try --standard=PSR1 .; try --standard=PSR2 .; try $P nothere.php; try --standard=Nope src
INPUT=src/bad.php try $P -; INPUT=src/Good.php try $P -; INPUT=src/bad.php try $P --stdin-path=src/x.php -
echo "$((same+differ)) calls: $same the same, $differ differ"

# These have no counterpart: phpcbf writes over a file without a copy, and breaks up the marks of a merge.
fine() { if [ "$1" = "$2" ]; then echo "fine     $3"; else differ=$((differ+1)); echo "WRONG    $3: $1, not $2"; fi; }
rm -rf "$tmp/p"; cp -a "$tmp/start" "$tmp/p"; cd "$tmp/p"
printf '<?php\n<<<<<<< HEAD\n$a=1;\n=======\n$a=2;\n>>>>>>> other\n' > src/merge.php; before=$(md5sum < src/merge.php)
"$whiff" --fix $P src/merge.php > /dev/null 2>&1; fine $? 2 "exit code for an unfinished merge"
fine "$(md5sum < src/merge.php)" "$before" "an unfinished merge stays as it is"
touch src/bad.php.phpwhiff-backup; before=$(md5sum < src/bad.php)
"$whiff" --fix $P src/bad.php > /dev/null 2>&1; fine $? 2 "exit code with an old copy in the way"
fine "$(md5sum < src/bad.php)" "$before" "a file with an old copy beside it stays as it is"
"$whiff" --fix $P src/notes.php > /dev/null 2>&1; fine "$(ls src | grep -c backup)" 1 "no copy is left behind"
"$whiff" $P src > /dev/null 2>&1; fine "$(md5sum < src/bad.php)" "$before" "nothing changes without --fix"
rm -r "$tmp"
[ $differ = 0 ]
