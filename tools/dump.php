<?php
/**
 * Prints PHP_CodeSniffer's tokens in the format of `phpwhiff --dump`.
 * Usage: php tools/dump.php PATH_TO_PHPCS FILE...
 */
ini_set('memory_limit', '-1');
require $argv[1].'/autoload.php';
new PHP_CodeSniffer\Util\Tokens();
$config = new PHP_CodeSniffer\Config(['--standard=PSR12', '-q']);
define('PHP_CODESNIFFER_CBF', false);
if (!defined('PHP_CODESNIFFER_VERBOSITY')) define('PHP_CODESNIFFER_VERBOSITY', 0);
$config->tabWidth = 4;
foreach (array_slice($argv, 2) as $path) {
    $src = file_get_contents($path);
    $out = "== $path\n";
    try {
        $t = new PHP_CodeSniffer\Tokenizers\PHP($src, $config, PHP_CodeSniffer\Util\Common::detectLineEndings($src));
    } catch (Throwable $e) {
        echo $out.get_class($e).' '.$e->getMessage()."\n";
        continue;
    }
    foreach ($t->getTokens() as $i => $x) {
        $out .= $i.' '.str_replace('T_DOUBLE_COLON', 'T_PAAMAYIM_NEKUDOTAYIM', $x['type'] ?? '?')." l{$x['line']} c{$x['column']} n{$x['length']} v{$x['level']} b".strlen($x['content']).' o'.strlen($x['orig_content'] ?? $x['content']);
        foreach (['sc' => 'scope_condition', 'so' => 'scope_opener', 'sx' => 'scope_closer', 'pw' => 'parenthesis_owner', 'po' => 'parenthesis_opener', 'px' => 'parenthesis_closer', 'bo' => 'bracket_opener', 'bx' => 'bracket_closer', 'ao' => 'attribute_opener', 'ax' => 'attribute_closer'] as $k => $f) {
            if (isset($x[$f])) $out .= " $k{$x[$f]}";
        }
        foreach (array_reverse(array_keys($x['nested_parenthesis'] ?? [])) as $p) $out .= " N$p";
        foreach (array_reverse(array_keys($x['conditions'])) as $p) $out .= " C$p";
        $out .= "\n";
    }
    $lines = $t->ignoredLines;
    ksort($lines);
    foreach ($lines as $l => $g) {
        if ($g === null) continue;
        $out .= "ignore $l";
        if (isset($g['.all'])) $out .= ' .all';
        $codes = array_map('strval', array_keys(array_diff_key($g, ['.all' => 1, '.except' => 1])));
        sort($codes, SORT_STRING);
        foreach ($codes as $c) $out .= " $c";
        $codes = array_map('strval', array_keys($g['.except'] ?? []));
        sort($codes, SORT_STRING);
        foreach ($codes as $c) $out .= " !$c";
        $out .= "\n";
    }
    echo $out;
}
