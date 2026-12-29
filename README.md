# phpwhiff

phpwhiff checks PHP code against a coding standard. It is
[PHP_CodeSniffer](https://github.com/PHPCSStandards/PHP_CodeSniffer) (`phpcs`) written again in
[Blood](https://github.com/anomalyco/blood): the same rules, options, settings files and reports, in one
small program. The PSR-1, PSR-2, PSR-12 and WordPress standards are built in.

It gives the same answers. With the WordPress standard, 188 WooCommerce files take 0.10 seconds, where `phpcs`
takes 9.9, or 2.7 on four cores.

![phpcs and phpwhiff on the same folder](demo.gif)

```
$ phpwhiff --standard=PSR12 --basepath=. src/Cart.php

FILE: src/Cart.php
----------------------------------------------------------------------
FOUND 3 ERRORS AFFECTING 2 LINES
----------------------------------------------------------------------
  7 | ERROR | [ ] Visibility must be declared on method "add"
 12 | ERROR | [x] Expected at least 1 space before "="; 0 found
 12 | ERROR | [x] Expected at least 1 space after "="; 0 found
----------------------------------------------------------------------
PHPCBF CAN FIX THE 2 MARKED SNIFF VIOLATIONS AUTOMATICALLY
----------------------------------------------------------------------
```

## How much faster

Seconds on four cores, PHP_CodeSniffer 3.13.6 on PHP 8.3.6 with WordPressCS 3.4.1, the middle one of several
runs, or a single run where `phpcs` needs over a minute. Both programs print the same totals.

With the WordPress standard, PHP's own syntax check included:

| What was checked | phpcs | phpcs `--parallel=4` | phpcs, unchanged files from its cache | phpwhiff |
|---|---|---|---|---|
| one WooCommerce file, `class-wc-order.php` | 0.33 | 0.34 | 0.07 | **0.024** |
| WooCommerce `includes/admin`, 172 files | 8.78 | 2.46 | 0.11 | **0.090** |
| the same and `includes/abstracts`, 188 files | 9.85 | 2.70 | 0.12 | **0.097** |
| WooCommerce `src`, 1,732 files | 70.1 | 20.1 | 0.50 | **0.36** |

With PSR-12, measured with phpwhiff 0.1.0:

| What was checked | phpcs | phpcs `--parallel=4` | phpcs, unchanged files from its cache | phpwhiff |
|---|---|---|---|---|
| one WooCommerce file, `class-wc-order.php` | 0.19 | 0.20 | 0.06 | **0.005** |
| WooCommerce `includes/admin`, 172 files | 2.89 | 0.90 | 0.46 | **0.031** |
| WooCommerce `src`, 1,732 files | 20.5 | 6.35 | 3.68 | **0.19** |
| Laravel `src`, 1,767 files | 11.0 | 2.92 | 0.18 | **0.062** |

phpwhiff uses less memory too. For WooCommerce `src` with the WordPress standard it is 32 MB instead of 227.

PHP_CodeSniffer uses one core unless you pass `--parallel`. phpwhiff uses all of them. It keeps no cache,
because a full run was quicker than PHP_CodeSniffer's cache in every case above.

These are times on one Linux machine. Run `tools/bench.py` to measure your own project.

## Is it really the same?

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

## What is not there yet

- **Other standards:** PSR-1, PSR-2, PSR-12, WordPress, WordPress-Core, WordPress-Extra and WordPress-Docs are
  complete. The Squiz, PEAR and Zend standards, PHPCompatibility, WooCommerce's own standard and VIP need rules
  that aren't here. phpwhiff then stops and names them, so that a clean result never means "not looked at".
  With `--partial` it runs the rules it has.
- **The syntax check needs PHP:** the WordPress standard includes `Generic.PHP.Syntax`, which asks PHP itself. If
  there is no `php`, phpwhiff says so and runs everything else.
- **Names of PHP's own functions:** some WordPress rules need them. phpwhiff has those of PHP 8.3 built in, while
  PHP_CodeSniffer asks the PHP it runs on.
- **Rules written in PHP:** your own sniff classes can't run, because there is no PHP inside.
- **Fixing:** there is no `phpcbf`. phpwhiff marks what `phpcbf` can fix, as the original does.
- **JavaScript and CSS files:** skipped. PHP_CodeSniffer 3 looks at them. Version 4 no longer does.
- **Less used options:** `--filter`, `--bootstrap`, `-a`, and the diff, blame, info and code reports.
- **Encodings:** UTF-8 only.

## Build it

You need the Blood compiler, version 0.0.26. The only dependency is `regex`, from Blood's own makers.

```
cd phpwhiff
blood build . -o phpwhiff
./phpwhiff --standard=PSR12 path/to/code
```

### On a Mac with Apple silicon

phpwhiff has been built and tested on Linux only. The code compiles for Apple silicon, but it has not run on
a Mac yet.

You need macOS 15 or newer.

1. Install Apple's command line tools if you don't have them: `xcode-select --install`.
2. Install the compiler as [its README](https://github.com/anomalyco/blood) says, and check that
   `blood --version` works.
3. In this folder, run `blood test`. All 24 tests should pass.
4. Run `blood build . -o phpwhiff`.
5. Go to a PHP project and run the new program. It finds `phpcs.xml` as `phpcs` does.

If you already use `phpcs`, compare the two on your own code first:

```
python3 tools/compare.py --phpcs vendor/squizlabs/php_codesniffer --whiff ./phpwhiff path/to/code
```

## Use it

```
phpwhiff                                 # the rules and folders of phpcs.xml
phpwhiff --standard=PSR12 src tests      # a standard and folders
phpwhiff --standard=WordPress my-plugin  # nothing else to install
phpwhiff -n --report=summary src         # errors only, one line for each file
phpwhiff --report=checkstyle src         # for a build server; also junit, json, csv, emacs
git diff --name-only | grep '\.php$' > changed.txt && phpwhiff --file-list=changed.txt
```

Exit codes are those of `phpcs` 3: 0 for clean, 1 for problems, 2 when `phpcbf` can fix some of them, and 3 when
the run could not start. `phpwhiff --help` has all the options.

## How it is made

| Files | What they do |
|---|---|
| `lexer.blood` | splits PHP into tokens as PHP itself does |
| `tokenize.blood`, `maps.blood`, `settle.blood` | the pairs, blocks and conditions that rules ask about |
| `psr1`, `psr2`, `psr12`, `generic`, `squiz`, `indent`, `comments`, `align` | the rules of PHP_CodeSniffer |
| `extra.blood`, `utils.blood`, `arraykey.blood` | the rules and helpers of PHPCSExtra and PHPCSUtils |
| the `wp_` files | the rules of WordPressCS |
| `lint.blood` | asks PHP for syntax errors |
| `ruleset.blood`, `options.blood` | `phpcs.xml` files and the command line |
| `check.blood`, `files.blood`, `reports.blood`, `main.blood` | the run and its reports |
| `rules.blood`, `standards.blood`, `templates.blood`, `tokens.blood`, `wpdata.blood`, `golden_tests.blood` | written by the scripts in `tools` |

## Credit and licence

The rules, their names and messages, and the reports are the work of others:

- [PHP_CodeSniffer](https://github.com/PHPCSStandards/PHP_CodeSniffer), by Greg Sherwood, Squiz, Juliette Reinders
  Folmer and many contributors. BSD 3-Clause.
- [WordPress Coding Standards](https://github.com/WordPress/WordPress-Coding-Standards), by John Godley and
  contributors. MIT.
- [PHPCSExtra](https://github.com/PHPCSStandards/PHPCSExtra) and
  [PHPCSUtils](https://github.com/PHPCSStandards/PHPCSUtils), by their contributors. LGPL 3.0 or later. This covers
  `extra.blood`, `utils.blood` and `arraykey.blood`.

phpwhiff is a rewrite of parts of them, and is not made or endorsed by any of them. The rest is under the BSD
3-Clause licence. See `LICENSE` and the folder `licenses`.
