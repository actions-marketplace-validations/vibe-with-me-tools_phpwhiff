# Changes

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
