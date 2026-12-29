# How much faster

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

The race in the README is the row of 188 files, at true speed.
