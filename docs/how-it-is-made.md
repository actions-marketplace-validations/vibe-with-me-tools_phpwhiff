# How it is made

Everything in the first column is in the folder `src`.

| Files | What they do |
|---|---|
| `lexer.blood` | splits PHP into tokens as PHP itself does |
| `tokenize.blood`, `maps.blood`, `settle.blood` | the pairs, blocks and conditions that rules ask about |
| `psr1`, `psr2`, `psr12`, `generic`, `squiz`, `indent`, `comments`, `align` | the rules of PHP_CodeSniffer |
| `extra.blood`, `utils.blood`, `arraykey.blood` | the rules and helpers of PHPCSExtra and PHPCSUtils |
| the `wp_` files | the rules of WordPressCS |
| `fixer.blood` | applies the changes that rules ask for, and reads the file again until none is left |
| `lint.blood` | asks PHP for syntax errors |
| `ruleset.blood`, `options.blood` | `phpcs.xml` files and the command line |
| `check.blood`, `files.blood`, `reports.blood`, `main.blood` | the run and its reports |
| `rules.blood`, `standards.blood`, `templates.blood`, `tokens.blood`, `wpdata.blood`, `golden_tests.blood` | written by the scripts in `tools` |

`tools/listen.json` and the generated files come from an installed PHP_CodeSniffer and WordPressCS. After a change to
a rule, run `blood test`, and then `tools/ci-compare.sh ./phpwhiff /some/folder`, which installs the originals and
compares half a million messages in under a minute, and then what both make of the same files when they fix them.

A rule says what is wrong and, right after that, what it would change: `r.fix(...)`, then `r.put(token, text)`,
`r.before`, `r.after` or `r.clear`. Changes between `r.begin()` and `r.end()` are made together or not at all. Nothing
of this happens in a plain check. As in `phpcbf`, a token is changed once in a pass, and the file is read again until
no rule wants a change.
