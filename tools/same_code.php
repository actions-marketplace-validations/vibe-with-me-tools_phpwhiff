<?php
/**
 * Tells what PHP makes of files, for tools/compare_fix.py: compiles each path on standard input without running it.
 *
 * Opcache prints the compiled code to standard error; this adds a line before each file, and what opcache leaves
 * out: the names, numbers and texts in the code.
 */
// What an escape in double quotes stands for. Others, such as \s, stay as they are; \u is rare enough to compare as it is.
$decode = static fn ($m) => ['n' => "\n", 'r' => "\r", 't' => "\t", 'v' => "\v", 'e' => "\e", 'f' => "\f"][$m[1]]
    ?? (is_numeric($m[1]) ? chr(octdec($m[1]) & 255) : ($m[1][0] === 'x' ? chr(hexdec(substr($m[1], 1))) : $m[1]));
$escape = '/\\\\([nrtvef\\\\$"]|[0-7]{1,3}|x[0-9A-Fa-f]{1,2})/';
foreach (explode("\n", trim(stream_get_contents(STDIN))) as $path) {
    fwrite(STDERR, "\n@@@@ $path\n");
    $code = file_get_contents($path);
    try {
        $tokens = token_get_all($code, TOKEN_PARSE);
        opcache_compile_file($path);
    } catch (Throwable $e) {
        fwrite(STDERR, "BROKEN " . $e->getMessage() . "\n");
        continue;
    }
    $words = [];
    $raw = false;
    foreach ($tokens as $token) {
        if (is_string($token)) {
            // A string with variables in it may hold white space and backslashes, but never as in a nowdoc.
            $raw = false;
            continue;
        }
        [$kind, $text] = $token;
        if ($kind === T_START_HEREDOC) {
            $raw = str_contains($text, "'");
        }
        if ($kind === T_CONSTANT_ENCAPSED_STRING) {
            $body = substr($text, ltrim($text)[0] === 'b' ? 2 : 1, -1);
            $text = 'text ' . ($text[0] === "'"
                ? strtr($body, ['\\\\' => '\\', "\\'" => "'"])
                : preg_replace_callback($escape, $decode, $body));
        } elseif (!in_array($kind, [T_VARIABLE, T_STRING, T_LNUMBER, T_DNUMBER, T_ENCAPSED_AND_WHITESPACE, T_INLINE_HTML, T_NAME_QUALIFIED, T_NAME_FULLY_QUALIFIED, T_NAME_RELATIVE], true)) {
            continue;
        }
        if ($kind === T_ENCAPSED_AND_WHITESPACE && !$raw) {
            $text = preg_replace_callback($escape, $decode, $text);
        }
        $words[] = $kind === T_INLINE_HTML ? "html $text" : $text;
    }
    fwrite(STDERR, "\n@@words " . json_encode($words, JSON_INVALID_UTF8_SUBSTITUTE) . "\n");
}
