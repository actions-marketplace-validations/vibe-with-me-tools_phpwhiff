#!/bin/bash
# Compare output and exit codes for ways of calling the tool, in a small made-up project.
#   tools/options.sh PHPCS_DIR BINARY
phpcs="$(realpath "$1")/bin/phpcs"; whiff="$(realpath "$2")"
tmp=$(mktemp -d); mkdir -p "$tmp/p/src/deep" "$tmp/p/vendor/x" "$tmp/p/tests" "$tmp/p/conf"; cd "$tmp/p" || exit 1
bad='<?php\nclass thing{\n    function Run_it( $a,$b=1 ){\n\tif($a){ return true ; }\n    }\n}\n'
printf "$bad" > src/bad.php; printf "$bad" > src/deep/worse.php; printf "$bad" > vendor/x/lib.php; printf "$bad" > tests/ThingTest.php; printf "$bad" > src/old.inc; printf "$bad" > src/page.phtml
printf '<?php\n\nnamespace App;\n\nclass Good\n{\n}\n' > src/Good.php
printf '<?php\n// %0130d\n$a = 1;\n' 1 > src/long.php; printf '<?php\n// phpcs:ignoreFile\nclass a{}\n' > src/skip.php
printf '<?php\n$a=1; // phpcs:ignore\n// phpcs:disable PSR12.Operators\n$b=2;\n// phpcs:enable\n$c=3;\n' > src/notes.php
printf '<?php\r\n$a = 1;\r\n' > src/dos.php; : > src/empty.php; printf 'hello\n' > src/text.php; printf '<?php\nif ($a) {\n' > src/broken.php
cat > one.xml <<'X'
<?xml version="1.0"?>
<ruleset name="One">
  <description>A test.</description>
  <file>src</file>
  <file>tests</file>
  <exclude-pattern>*/deep/*</exclude-pattern>
  <arg name="extensions" value="php,inc"/>
  <arg value="sp"/>
  <arg name="colors"/>
  <rule ref="PSR12">
    <exclude name="PSR12.Operators.OperatorSpacing"/>
  </rule>
  <rule ref="Generic.Files.LineLength">
    <properties><property name="lineLimit" value="50"/><property name="absoluteLineLimit" value="90"/></properties>
  </rule>
  <rule ref="PSR1.Classes.ClassDeclaration.MissingNamespace"><type>warning</type></rule>
  <rule ref="Squiz.Classes.ValidClassName.NotCamelCaps"><message>Name %s is odd</message><severity>7</severity></rule>
  <rule ref="PSR1.Files.SideEffects"><exclude-pattern>src/*</exclude-pattern></rule>
</ruleset>
X
cat > two.xml <<'X'
<ruleset name="Two"><file>src/bad.php</file><file>src/long.php</file><rule ref="Generic.Files.LineLength"/><rule ref="Generic.PHP.LowerCaseConstant"/><rule ref="PSR12.Classes"/></ruleset>
X
cat > three.xml <<'X'
<ruleset name="Three"><rule ref="./one.xml"><exclude name="Generic.Files.LineLength.TooLong"/></rule><rule ref="Generic.WhiteSpace.ScopeIndent"><properties><property name="indent" value="2"/><property name="tabIndent" value="true"/></properties></rule></ruleset>
X
cat > four.xml <<'X'
<ruleset name="Four"><rule ref="PSR12"/><rule ref="Generic.Files.LineLength.TooLong"><severity>0</severity></rule><rule ref="PSR1.Classes.ClassDeclaration"><include-pattern>*/tests/*</include-pattern></rule><rule ref="PSR2.Classes"><severity>3</severity></rule><rule ref="PSR12.Operators.OperatorSpacing.NoSpaceBefore"><type>warning</type></rule></ruleset>
X
same=0; differ=0
# PHP_CodeSniffer takes files in the order the disk gives them, phpwhiff in the order of their names,
# so the lines are sorted here; tools/reports.sh compares the order too.
clean() { sed -E -e 's/^Time: .*$/Time/' -e 's/phpwhiff/phpcs/g' -e 's/^\S* *([0-9]+ \/ [0-9]+ \([0-9]+%\))$/\1/' | sort; }
try() {
    php "$phpcs" "$@" < "${INPUT:-/dev/null}" > "$tmp/a0" 2>"$tmp/ae"; local x=$?; "$whiff" "$@" < "${INPUT:-/dev/null}" > "$tmp/b0" 2>"$tmp/be"; local y=$?
    clean < "$tmp/a0" > "$tmp/a"; clean < "$tmp/b0" > "$tmp/b"
    # When a run can't start, only the exit code is compared.
    if [ $x = 3 ] && [ $y = 3 ]; then : > "$tmp/a"; : > "$tmp/b"; fi
    if cmp -s "$tmp/a" "$tmp/b" && [ $x = $y ]; then same=$((same+1)); [ -n "$ALL" ] && echo "same     exit $x  $(wc -c < "$tmp/a") bytes  $*"
    else differ=$((differ+1)); echo "DIFFERS  exit $x and $y: $*"; diff "$tmp/a" "$tmp/b" | head -"${LINES_SHOWN:-10}"; head -2 "$tmp/be"; fi
}
for s in PSR1 PSR12 one.xml two.xml three.xml four.xml PSR1,PSR12; do try --standard=$s src; try --standard=$s . -s; try --standard=$s --report=csv; try --standard=$s --report=summary src tests; try -e --standard=$s; done
P="--standard=PSR12"
try $P src/Good.php; try $P src/long.php; try $P -n src/long.php; try $P -w -n src/long.php; try $P src/skip.php; try $P src/empty.php; try $P src/text.php; try $P src/broken.php
try $P --extensions=inc,phtml src; try $P --extensions=php,inc/php src; try $P --ignore=deep src; try $P '--ignore=*/deep/*,*/tests/*' .; try $P '--ignore=src/*' .
try $P -l src; try $P --basepath=. src; try $P --basepath=src --report=csv src; try $P --basepath="$tmp/p/src" --report=emacs src
try $P --error-severity=8 src; try $P --warning-severity=0 src; try $P --warning-severity=8 --error-severity=1 src; try $P --severity=0 src
try $P --report=full --report=summary --report-csv=out.csv src/bad.php; try $P --report-file=out.txt src/bad.php; try $P --report-width=60 src; try $P --report-width=40 src; try $P --report-width=300 -s src
try $P -q src; try $P -s -n src; try $P -sn src; try $P -ns --report=source src; try $P --no-colors src; try $P -p src/bad.php src/long.php src/skip.php; try $P --parallel=2 src
try $P --tab-width=4 src; try $P --encoding=iso-8859-1 src; try $P --bootstrap= src
try $P --runtime-set ignore_warnings_on_exit 1 src/long.php; try $P --runtime-set ignore_errors_on_exit 1 src/bad.php; try $P -d memory_limit=1G src/bad.php
try $P --ignore-annotations src/notes.php; try $P src/notes.php; try $P --sniffs=Generic.Files.LineLength src; try $P --exclude=Generic.Files.LineLength,PSR12.Classes.ClosingBrace src
try $P nothere.php; try --standard=Nope src; try $P --nope src; try $P --sniffs=Nope src; try $P --sniffs=A.B.C src; try --standard=nothere.xml src; try $P --report=nope src; try $P --severity src
try $P --file-list=list.txt; printf 'src/bad.php\nsrc/long.php\n' > list.txt; try $P --file-list=list.txt; try $P src/bad.php src/bad.php ./src/bad.php; try $P "$tmp/p/src/bad.php"
INPUT=src/bad.php try $P -; INPUT=src/bad.php try $P --stdin-path=src/other.php -; INPUT=src/bad.php try $P --stdin-path=src/other.php --report=json -; INPUT=src/bad.php try $P; INPUT=src/bad.php try $P -q --report=emacs --stdin-path="$tmp/p/src/x.php" -
try --version; try -i; try
for f in phpcs.xml.dist phpcs.xml .phpcs.xml.dist .phpcs.xml; do cp two.xml $f; try; try src; cd src; try .; cd ..; rm $f; done
cp one.xml phpcs.xml; try; try src/bad.php; try --report=summary; try -n --no-colors; try --standard=PSR1; rm phpcs.xml
echo "$((same+differ)) calls: $same the same, $differ differ"
rm -r "$tmp"
