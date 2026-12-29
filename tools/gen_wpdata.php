<?php
/**
 * Writes wpdata.blood: the names that the WordPress rules know, out of WordPressCS and of PHP itself.
 *
 *     php tools/gen_wpdata.php VENDOR_DIR > src/wpdata.blood
 */
$vendor = $argv[1];
$php = [
    'functions'  => array_map('strtolower', get_defined_functions()['internal']),
    'classes'    => get_declared_classes(), 'interfaces' => get_declared_interfaces(), 'traits' => get_declared_traits(),
];
require $vendor . '/squizlabs/php_codesniffer/autoload.php';
PHP_CodeSniffer\Autoload::loadFile($vendor . '/squizlabs/php_codesniffer/src/Util/Tokens.php');
defined('PHP_CODESNIFFER_VERBOSITY') || define('PHP_CODESNIFFER_VERBOSITY', 0);
defined('PHP_CODESNIFFER_CBF') || define('PHP_CODESNIFFER_CBF', false);
defined('PHP_CODESNIFFER_IN_TESTS') && exit("no\n");
$constants = array_keys(get_defined_constants());
spl_autoload_register(function ($c) use ($vendor) {
    foreach (['WordPressCS\\WordPress\\' => '/wp-coding-standards/wpcs/WordPress/', 'PHPCSUtils\\' => '/phpcsstandards/phpcsutils/PHPCSUtils/'] as $ns => $dir) {
        if (strpos($c, $ns) === 0) {
            $f = $vendor . $dir . str_replace('\\', '/', substr($c, strlen($ns))) . '.php';
            if (is_file($f)) { require_once $f; }
        }
    }
});
const NS = 'WordPressCS\\WordPress\\';
function prop(string $class, string $name) {
    $r = new ReflectionClass(NS . $class);
    $o = $r->isInstantiable() ? $r->newInstance() : null;
    $p = $r->getProperty($name);
    $p->setAccessible(true);
    return $p->getValue($o);
}
/** The default of a trait's property. */
function trait_prop(string $trait, string $name) { return (new ReflectionClass(NS . 'Helpers\\' . $trait))->getDefaultProperties()[$name]; }
function q($s): string { return '"' . str_replace(['\\', '"', '$', "\n"], ['\\\\', '\\"', '$$', '\\n'], (string) $s) . '"'; }
/** A list of tuples as a constant. */
function table(string $name, string $type, array $rows, string $doc): void {
    echo "\n/// $doc\npub const $name: [$type; ", count($rows), "] = [\n";
    foreach ($rows as $r) { echo '    ', is_array($r) ? '(' . implode(', ', $r) . ')' : $r, ",\n"; }
    echo "]\n";
}
$S = 'Sniffs\\';
$low = fn(array $a) => array_map('strtolower', $a);
$deprecated = prop($S . 'WP\\DeprecatedFunctionsSniff', 'deprecated_functions');
$old_classes = prop($S . 'WP\\DeprecatedClassesSniff', 'deprecated_classes');
$old_params = prop($S . 'WP\\DeprecatedParametersSniff', 'target_functions');
$old_values = prop($S . 'WP\\DeprecatedParameterValuesSniff', 'target_functions');
$caps = prop($S . 'WP\\CapabilitiesSniff', 'target_functions');
$i18n = prop($S . 'WP\\I18nSniff', 'i18n_functions');
$domains = prop($S . 'Utils\\I18nTextDomainFixerSniff', 'target_functions');
$cache = $S . 'DB\\DirectDatabaseQuerySniff';
$constant_instead = prop($S . 'WP\\DiscouragedConstantsSniff', 'discouraged_constants');
$classes = [];
$r = new ReflectionClass(NS . $S . 'WP\\ClassNameCaseSniff');
$names = $r->newInstance();
foreach (prop($S . 'WP\\ClassNameCaseSniff', 'class_groups') as $g) {
    $p = $r->getProperty($g); $p->setAccessible(true);
    foreach ($p->getValue($names) as $c) {
        if (isset($classes[strtolower($c)])) { fwrite(STDERR, "twice: $c\n"); }
        $classes[strtolower($c)] = $c;
    }
}
$bans = [];
$banned = [];
$starts = [];
foreach (['DB.RestrictedFunctions', 'DateTime.RestrictedFunctions', 'PHP.DevelopmentFunctions', 'PHP.DiscouragedPHPFunctions', 'PHP.DontExtract', 'PHP.RestrictedPHPFunctions', 'Security.SafeRedirect', 'WP.AlternativeFunctions', 'WP.DiscouragedFunctions'] as $rule) {
    $class = NS . $S . str_replace('.', '\\', $rule) . 'Sniff';
    foreach ((new $class())->getGroups() as $group => $g) {
        $bans[] = [q("WordPress.$rule"), q($group), $g['type'] === 'error' ? 'true' : 'false', q($g['since'] ?? ''), q(' ' . implode(' ', $low($g['functions'])) . ' '), q(' ' . implode(' ', $low(array_keys($g['allow'] ?? []))) . ' '), q($g['message'])];
        foreach ($low($g['functions']) as $f) { if (substr($f, -1) === '*') { $starts[substr($f, 0, -1)] = 1; } else { $banned[] = $f; } }
    }
}
$hooks = (new ReflectionClass(NS . 'Helpers\\WPHookHelper'))->getStaticPropertyValue('hookInvokeFunctions');
$lists = [
    // Function names, in lower case.
    'W_PHP_FUNCTION' => $php['functions'],
    'W_PLUGGABLE' => $low(array_keys(prop($S . 'NamingConventions\\PrefixAllGlobalsSniff', 'pluggable_functions'))),
    'W_DEPRECATED' => $low(array_keys($deprecated)),
    'W_SANITIZING' => array_keys(trait_prop('SanitizationHelperTrait', 'sanitizingFunctions')),
    'W_UNSLASH_SANITIZING' => array_keys(trait_prop('SanitizationHelperTrait', 'unslashingSanitizingFunctions')),
    'W_ESCAPING' => array_keys(trait_prop('EscapingFunctionsTrait', 'escapingFunctions')),
    'W_AUTO_ESCAPED' => array_keys(trait_prop('EscapingFunctionsTrait', 'autoEscapedFunctions')),
    'W_PRINTING' => array_keys(trait_prop('PrintingFunctionsTrait', 'printingFunctions')),
    'W_MAY_SILENCE' => array_keys(prop($S . 'PHP\\NoSilencedErrorsSniff', 'allowedFunctionsList')),
    'W_CACHE_GET' => array_keys(prop($cache, 'cacheGetFunctions')),
    'W_CACHE_SET' => array_keys(prop($cache, 'cacheSetFunctions')),
    'W_CACHE_DELETE' => array_keys(prop($cache, 'cacheDeleteFunctions')),
    'W_FORMATTING' => array_keys((new ReflectionClass(NS . 'Helpers\\FormattingFunctionsHelper'))->getStaticPropertyValue('formattingFunctions')),
    'W_OLD_PARAMETER' => $low(array_keys($old_params)),
    'W_OLD_VALUE' => $low(array_keys($old_values)),
    'W_CAPABILITY_CALL' => $low(array_keys($caps)),
    'W_I18N' => $low(array_keys($i18n)),
    'W_DOMAIN_CALL' => $low(array_keys($domains)),
    'W_BANNED' => $banned,
    'W_HOOK' => array_diff(array_keys($hooks), ['do_action_deprecated', 'apply_filters_deprecated']),
    'W_NONCE' => array_keys(prop($S . 'Security\\NonceVerificationSniff', 'nonceVerificationFunctions')),
    'W_MENU' => array_keys(prop($S . 'Security\\PluginMenuSlugSniff', 'target_functions')),
    'W_META' => array_keys(prop($S . 'WP\\GetMetaSingleSniff', 'target_functions')),
    'W_ENQUEUE' => array_keys(prop($S . 'WP\\EnqueuedResourceParametersSniff', 'target_functions')),
    'W_STRICT' => array_keys(prop($S . 'PHP\\StrictInArraySniff', 'target_functions')),
    'W_WALKING' => ['array_map', 'map_deep'],
    'W_UNSLASHING' => array_keys((new ReflectionClass(NS . 'Helpers\\UnslashingFunctionsHelper'))->getStaticPropertyValue('unslashingFunctions')),
    'W_TYPE_TEST' => array_keys((new ReflectionClass(NS . 'Helpers\\ContextHelper'))->getStaticPropertyValue('typeTestFunctions')),
    'W_KEY_EXISTS' => ['array_key_exists', 'key_exists'],
    'W_COMPARES_ITEMS' => ['in_array', 'array_search', 'array_keys'],
    // Class names, in lower case.
    'W_PHP_CLASS' => $low($php['classes']),
    'W_PHP_INTERFACE' => $low($php['interfaces']),
    'W_PLUGGABLE_CLASS' => $low(array_keys(prop($S . 'NamingConventions\\PrefixAllGlobalsSniff', 'pluggable_classes'))),
    'W_WP_CLASS' => array_keys($classes),
    'W_OLD_CLASS' => $low(array_keys($old_classes)),
    'W_TEST_CLASS' => $low(array_keys(trait_prop('IsUnitTestTrait', 'known_test_classes'))),
    // Other names, as they are written.
    'W_PHP_CONSTANT' => $constants,
    'W_CORE_CONSTANT' => array_keys(prop($S . 'NamingConventions\\PrefixAllGlobalsSniff', 'allowed_core_constants')),
    'W_BAD_CONSTANT' => array_keys($constant_instead),
    'W_WP_GLOBAL' => array_keys((new ReflectionClass(NS . 'Helpers\\WPGlobalVariablesHelper'))->getStaticPropertyValue('wp_globals')),
    'W_CAPABILITY' => array_keys(prop($S . 'WP\\CapabilitiesSniff', 'core_capabilities')),
    'W_OLD_CAPABILITY' => array_keys(prop($S . 'WP\\CapabilitiesSniff', 'deprecated_capabilities')),
    'W_ROLE' => array_keys(prop($S . 'WP\\CapabilitiesSniff', 'core_roles')),
    'W_RESERVED_TYPE' => array_keys(prop($S . 'NamingConventions\\ValidPostTypeSlugSniff', 'reserved_names')),
    'W_MIXED_CASE' => array_keys(prop($S . 'NamingConventions\\ValidVariableNameSniff', 'wordpress_mixed_case_vars')),
    'W_MIXED_CASE_MEMBER' => array_keys(prop($S . 'NamingConventions\\ValidVariableNameSniff', 'allowed_mixed_case_member_var_names')),
];
$words = [];
$bit = 0;
echo "/// The names that the WordPress rules know: WordPressCS ", '3.4.1', " (MIT) lists them, and PHP ", PHP_MAJOR_VERSION, '.', PHP_MINOR_VERSION, " its own.\n/// Written by tools/gen_wpdata.php.\nnamespace whiff\n\n";
foreach ($lists as $name => $list) {
    echo "pub const $name: u64 = ", sprintf('0x%x', 1 << $bit), "\n";
    foreach ($list as $w) { $words[$w] = ($words[$w] ?? 0) | (1 << $bit); }
    $bit++;
}
ksort($words, SORT_STRING);
$size = 1; while ($size < 2.2 * count($words)) { $size *= 2; }
$slots = array_fill(0, $size, 0);
$n = 0;
$longest = 0;
foreach ($words as $w => $_) {
    $w = (string) $w;
    $n++;
    $longest = max($longest, strlen($w));
    $h = 0x811c9dc5;
    for ($i = 0; $i < strlen($w); $i++) { $h = (($h ^ ord($w[$i])) * 16777619) & 0xffffffff; }
    $h ^= $h >> 15;
    $s = $h & ($size - 1);
    while ($slots[$s]) { $s = ($s + 1) & ($size - 1); }
    $slots[$s] = $n;
}
echo "\npub const WORD_LIMIT: u64 = $longest\npub const WORD_MASK: u32 = ", $size - 1, "\n";
function packed(string $name, string $type, array $items): void {
    echo "\npub const $name: [$type; ", count($items), "] = [\n";
    foreach (explode("\n", wordwrap(implode(', ', $items), 150)) as $l) { echo '    ', $l, "\n"; }
    echo "]\n";
}
echo "\npub const WORDS: [str; ", count($words), "] = [\n";
foreach (array_chunk(array_keys($words), 6) as $c) { echo '    ', implode(', ', array_map('q', $c)), ",\n"; }
echo "]\n";
packed('WORD_LISTS', 'u64', array_map(fn($x) => sprintf('0x%x', $x), array_values($words)));
packed('WORD_SLOTS', 'u16', $slots);

$rows = [];
foreach ($deprecated as $f => $d) { $rows[strtolower($f)] = [q(strtolower($f)), q($d['alt'] ?? ''), q($d['version'])]; }
ksort($rows, SORT_STRING);
table('DEPRECATED_FUNCTIONS', '(str, str, str)', $rows, 'A function, what to use instead, and the version of WordPress that gave it up.');
$rows = [];
foreach ($old_classes as $f => $d) { $rows[] = [q(strtolower($f)), q($d['alt'] ?? ''), q($d['version'])]; }
table('DEPRECATED_CLASSES', '(str, str, str)', $rows, 'The same for classes.');
$rows = [];
foreach ($old_params as $f => $ps) { foreach ($ps as $at => $p) {
    $v = $p['value'];
    $kind = $v === null ? 'null' : ($v === true ? 'true' : ($v === false ? 'false' : ($v === [] ? 'array' : 'text')));
    if ($kind === 'text' && !is_string($v)) { $kind = 'number'; }
    $rows[] = [q($f), $at, q($p['name']), q($kind), q($kind === 'array' ? '' : ($kind === 'null' ? '' : ($kind === 'true' ? '1' : ($kind === 'false' ? '' : $v)))), q($p['version'])];
} }
table('DEPRECATED_PARAMETERS', '(str, i64, str, str, str, str)', $rows, 'A function, the place and name of a parameter it no longer uses, the kind and text of its default, and the version.');
$rows = [];
foreach ($old_values as $f => $ps) { foreach ($ps as $at => $p) { foreach ($p['values'] as $v => $d) { $rows[] = [q($f), $at, q($p['name']), q($v), q($d['alt'] ?? ''), q($d['version'])]; } } }
table('DEPRECATED_VALUES', '(str, i64, str, str, str, str)', $rows, 'A function, the place and name of a parameter, a value it no longer takes, what to use instead, and the version.');
$rows = [];
foreach ($caps as $f => $d) { $rows[] = [q($f), $d['position'], q($d['name'])]; }
table('CAPABILITY_CALLS', '(str, i64, str)', $rows, 'A function, and the place and name of its parameter for a capability.');
$rows = [];
foreach ($domains as $f => $d) { $rows[] = [q($f), $d['position'], q($d['name'])]; }
table('DOMAIN_CALLS', '(str, i64, str)', $rows, 'A function, and the place and name of its parameter for the text domain.');
$rows = [];
foreach ($i18n as $f => $k) { $rows[] = [q($f), q($k)]; }
table('I18N_CALLS', '(str, str)', $rows, 'A translation function and the sort of parameters it takes.');
$rows = [];
foreach ($constant_instead as $f => $k) { $rows[] = [q($f), q($k)]; }
table('CONSTANTS_INSTEAD', '(str, str)', $rows, 'A constant to avoid and what to use for it.');
ksort($classes, SORT_STRING);
table('WP_CLASSES', 'str', array_map('q', $classes), 'The classes of WordPress as they are written, sorted by their names in lower case.');
$rows = [];
foreach (prop($S . 'PHP\\IniSetSniff', 'safe_options') as $o => $d) { $rows[] = [q($o), q(implode(' ', $d['valid_values'] ?? []))]; }
table('SAFE_OPTIONS', '(str, str)', $rows, 'A setting of PHP that may change, and the values it may take; empty for any.');
$rows = [];
foreach (prop($S . 'PHP\\IniSetSniff', 'disallowed_options') as $o => $d) { $rows[] = [q($o), q(implode(' ', $d['invalid_values'] ?? [])), q($d['message'])]; }
table('BAD_OPTIONS', '(str, str, str)', $rows, 'A setting of PHP that must not change, the values it must not take, and why.');
echo "\n/// Functions to avoid: the rule, its group, whether it is an error, since when there is another way, the names, those left out, and the message.\n";
echo "pub struct Ban { pub rule: str, pub group: str, pub error: bool, pub since: str, pub names: str, pub allowed: str, pub text: str }\n\n";
echo "pub const BANS: [Ban; ", count($bans), "] = [\n";
foreach ($bans as $b) { echo "    Ban { rule: $b[0], group: $b[1], error: $b[2], since: $b[3], names: $b[4], allowed: $b[5], text: $b[6] },\n"; }
echo "]\n\n/// How the names of whole families of such functions start.\npub const BANNED_STARTS: [str; ", count($starts), "] = [", implode(', ', array_map('q', array_keys($starts))), "]\n";
fwrite(STDERR, count($words) . " words, $size slots, longest $longest, $bit lists\n");
