"""Write standards.blood: the rulesets of PSR1, PSR2, PSR12 and WordPress as their projects ship them, without
comments, and the names of every rule of those projects, so that a missing one can be named.

    python3 -I tools/gen_standards.py VENDOR_DIR src/rules.blood > src/standards.blood
"""
import os
import re
import sys

root = os.path.join(sys.argv[1], 'squizlabs', 'php_codesniffer', 'src', 'Standards')
extra = os.path.join(sys.argv[1], 'phpcsstandards', 'phpcsextra')
wpcs = os.path.join(sys.argv[1], 'wp-coding-standards', 'wpcs')
order = re.findall(r'"([A-Z]\w+\.\w+\.\w+)"', open(sys.argv[2]).read())
known = []
for place, std in [(root, s) for s in sorted(os.listdir(root))] + [(extra, s) for s in ('Modernize', 'NormalizedArrays', 'Universal')] + [(wpcs, 'WordPress')]:
    base = os.path.join(place, std, 'Sniffs')
    for group in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        for name in sorted(os.listdir(os.path.join(base, group))):
            if name.endswith('Sniff.php'):
                text = open(os.path.join(base, group, name)).read()
                if not re.search(r'^abstract class', text, re.M):
                    known.append(f'{std}.{group}.{name[:-9]}')
# The rules that exist here come first, in the order the original runs them.
known.sort(key=lambda n: (order.index(n) if n in order else len(order)))

print('/// The standards that come with the program: rulesets of PHP_CodeSniffer and WordPressCS, without comments.')
print('/// Written by tools/gen_standards.py.')
print('///\n/// PSR1, PSR2 and PSR12 rulesets: copyright 2012 Squiz Pty Ltd, copyright 2023 PHPCSStandards and')
print('/// contributors, BSD 3-Clause. WordPress rulesets: copyright 2009 John Godley and contributors, MIT.')
print('/// See LICENSE.')
print('namespace whiff\n')
for std in ('PSR1', 'PSR2', 'PSR12', 'WordPress', 'WordPress-Core', 'WordPress-Docs', 'WordPress-Extra'):
    text = open(os.path.join(wpcs if std.startswith('W') else root, std, 'ruleset.xml')).read()
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'\n\s*(?=\n)', '', text).strip()
    print(f'pub const {std.upper().replace("-", "_")}: str = r#"{text}\n"#\n')
print('/// Every rule of PHP_CodeSniffer 3.13, PHPCSExtra 1.5 and WordPressCS 3.4.')
print(f'pub const KNOWN_RULES: [str; {len(known)}] = [')
line = '   '
for n in known:
    if len(line) + len(n) + 4 > 118:
        print(line)
        line = '   '
    line += f' "{n}",'
print(line + '\n]')
