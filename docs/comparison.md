# Is it really the same?

`tools/compare.py` runs both programs on the same files and compares every message: its line, column, rule,
type, severity, text, and whether it can be fixed.

| Standard | Real files | Messages | Same result |
|---|---|---|---|
| WordPress | 31,034 | 6.55 million | 31,019 |
| PSR-12 | 32,252 | 4.07 million | 32,247 |
| PSR-2 | 32,252 | 3.96 million | 32,250 |
| PSR-1 | 32,252 | 92 thousand | 32,251 |

The files are those of WooCommerce, Gutenberg, WordPress, Laravel with its packages, a shop, and
PHP_CodeSniffer with its own test files. For the PSR rows the test files count too.

On the other 15 files of the WordPress row PHP_CodeSniffer stops with a PHP error of its own. phpwhiff checks
them. In 54 files, two messages about the same place come in another order. The test files of WordPressCS and
PHPCSExtra also give the same messages, 73,540 in 879 files, except for 8 on which the original stops.

In the PSR rows, five files differ:

- One has a class name that isn't UTF-8. PHP_CodeSniffer writes broken JSON for it. phpwhiff puts a
  replacement character in the name.
- Four are test files on which PHP_CodeSniffer stops with a PHP error of its own. phpwhiff checks them.

Then there are these checks:

- **Broken code:** 9,000 files were damaged at random. phpwhiff got through all of them. PHP_CodeSniffer
  stopped with an error of its own on 707 of them under PSR-12. On the rest the messages are the same, but for
  a name that isn't UTF-8 in three files.
- **Broken code, WordPress standard:** 3,000 of those files were compared. 2,720 give the same messages. On 267 the
  original stopped. Four differ by one message, and nine couldn't be compared, because the original wrote broken
  JSON for them.
- **Settings files:** 900 files checked with the `phpcs.xml.dist` of WordPress itself give the same messages.
  So do 900 files with a plugin's settings: prefixes, text domain, lowest WordPress version, own escaping functions.
- **Reports:** `tools/reports.sh` compares all eight reports byte for byte, in 42 forms.
- **Options:** `tools/options.sh` calls both in 115 ways in a made-up project, and compares output and exit
  codes. 112 are the same. The other three are `--version`, `-i`, and an encoding other than UTF-8.

What you may notice:

- **Order of files:** phpwhiff lists files by name. PHP_CodeSniffer takes them as the disk returns them.
- **Errors of the run itself:** these go to standard error, not into the report.
- **Paths outside `--basepath`:** they stay whole. PHP_CodeSniffer takes off the first slash.
- **Text domain in a plugin header:** `WordPress.Utils.I18nTextDomainFixer` looks at every plugin header.
  PHP_CodeSniffer looks for the first one in a run only.
- **Settings in comments:** a `phpcs:set` comment counts for its own file. In PHP_CodeSniffer it also
  changes the files that are checked after it.
