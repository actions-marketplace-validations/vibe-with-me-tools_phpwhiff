# Use it in your project

phpwhiff reads the `phpcs.xml`, `phpcs.xml.dist`, `.phpcs.xml` or `.phpcs.xml.dist` that you already have. Exit codes
are those of `phpcs` 3: 0 for clean, 1 for problems, 2 when `--fix` can fix some of them, and 3 when the run could
not start.

## Fix what can be fixed

```
phpwhiff --fix src
```

This changes the files, with the rules of your `phpcs.xml`, as `phpcbf` does. Commit your work first, and look at
`git diff` afterwards. With `--suffix=.fixed` the files stay as they are and the fixed code goes into `name.php.fixed`.
From standard input, `phpwhiff --fix -` prints the fixed code.

Exit codes are those of `phpcbf` 3: 0 when there was nothing to fix, 1 when everything that can be fixed was, 2 when
a file could not be, and 3 when the run could not start. So a script has to take 1 for a success.

While a file is written, a copy of the old one lies beside it, with `.phpwhiff-backup` behind its name. If a run is cut
short in that moment, the copy stays, and phpwhiff leaves the file alone until you have put things right and removed it.

## Only the files you changed

```
git diff --name-only --diff-filter=d | grep '\.php$' > changed.txt && phpwhiff --file-list=changed.txt
```

## Before each commit

Save this as `.git/hooks/pre-commit` and make it executable with `chmod +x .git/hooks/pre-commit`:

```sh
#!/bin/sh
files=$(mktemp)
trap 'rm -f "$files"' EXIT
git diff --cached --name-only --diff-filter=d -- '*.php' > "$files"
[ ! -s "$files" ] || phpwhiff --file-list="$files"
```

It checks the files as they are on disk. `git commit --no-verify` skips it.

## With pre-commit

For [pre-commit](https://pre-commit.com), with `phpwhiff` on your PATH:

```yaml
repos:
  - repo: local
    hooks:
      - id: phpwhiff
        name: phpwhiff
        entry: phpwhiff
        language: system
        types: [php]
        require_serial: true
```

## On GitHub

The action installs phpwhiff and shows each message beside its line in the pull request. The job fails when there are
problems, as it does with `phpcs`.

```yaml
name: Code style
on: [pull_request]
jobs:
  phpwhiff:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: vibe-with-me-tools/phpwhiff@v0.3.0
        with:
          args: --standard=WordPress src
```

Leave out `args` to use your own `phpcs.xml`. `version: 0.3.0` keeps the program at that release. Without it, the
newest one is used.

## Beside phpcs

Keep `phpcs` and `phpcbf` in `composer.json` for now. A good first step is to let phpwhiff answer in the editor and before
commits, and to keep `phpcs` as the last word on the build server until you trust the two to agree. To compare them
on your own code:

```
python3 tools/compare.py --phpcs vendor/squizlabs/php_codesniffer --whiff ./phpwhiff --standard PSR12 path/to/code
```

Give `--standard` the path of your `phpcs.xml` to compare with your own settings. `tools/compare_fix.py` takes the
same options and compares what `phpcbf` and `phpwhiff --fix` make of your files, on copies.
