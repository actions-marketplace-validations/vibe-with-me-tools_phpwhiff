# Changes

## 0.3.0

phpwhiff fixes now, too. `phpwhiff --fix` does the work of `phpcbf`, with the same options, report and exit codes.

- Every rule of PSR-1, PSR-2, PSR-12 and the WordPress standards that `phpcbf` can fix, phpwhiff can fix as well.
- Both fixed 19,356 real files with PSR-12 and with the WordPress standard, and the results are the same byte for byte.
  The exceptions: 12 files on which `phpcbf` stops with a PHP error, and 7 that it turns into broken PHP. phpwhiff
  keeps those valid.
- 188 WooCommerce files with the WordPress standard are fixed in 0.32 seconds. `phpcbf` takes 12 on four cores and 35 on
  one. Those are times on one Linux machine with four cores.
- `--suffix` writes the fixed code to other files. Without it, your files change, so commit first.
- A file that a link in the same folder leads to is checked once, as in PHP_CodeSniffer. Before, it was checked twice.

Checking works as in 0.2.0: both give the same output for 20,297 files.

## 0.2.0

The first release. phpwhiff is PHP_CodeSniffer, written again in Blood. It reads your `phpcs.xml` and gives the same
messages, much sooner: 188 WooCommerce files with the WordPress standard take 0.10 seconds, where `phpcs` takes 2.70
on four cores and 9.85 on one. Those are times on one Linux machine with four cores.

- PSR-1, PSR-2, PSR-12, WordPress, WordPress-Core, WordPress-Extra and WordPress-Docs are complete.
- The full, summary, source, checkstyle, junit, json, csv and emacs reports are there, and the options most people use.
- There is no `phpcbf` yet, and sniffs written in PHP can't run. The README lists what else is missing.

There is a program for Linux on x64 and arm64, and for Macs with Apple silicon and macOS 15 or newer. The one called
`static` needs no libraries, for Alpine and other small systems. `SHA256SUMS` has the sums to check a download.

The rules, their names and their messages come from PHP_CodeSniffer, WordPress Coding Standards, PHPCSExtra and
PHPCSUtils. Their licences are in every download, and in `LICENSE`. phpwhiff is not made or endorsed by them.
