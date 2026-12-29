"""Write templates.blood: the messages of PHP_CodeSniffer and WordPressCS that have a place for a value in them.

    python3 -I tools/gen_templates.py VENDOR_DIR src/rules.blood > src/templates.blood

A ruleset can replace a message and use the same values, so they have to be found in the finished text.
"""
import os
import re
import sys

src = sys.argv[1] + '/squizlabs/php_codesniffer/src'
names = re.findall(r'"([^"]+)"', re.search(r'RULE_NAMES.*?= \[(.*?)\n\]', open(sys.argv[2]).read(), re.S)[1])


def path(name):
    a, b, c = name.split('.')
    if a == 'WordPress':
        return f'{sys.argv[1]}/wp-coding-standards/wpcs/WordPress/Sniffs/{b}/{c}Sniff.php'
    if a in ('Universal', 'NormalizedArrays', 'Modernize'):
        return f'{sys.argv[1]}/phpcsstandards/phpcsextra/{a}/Sniffs/{b}/{c}Sniff.php'
    return f'{src}/Standards/{a}/Sniffs/{b}/{c}Sniff.php'


def texts(file, seen):
    if file in seen or not os.path.exists(file):
        return []
    seen.add(file)
    code = re.sub(r"'\s*\.\s*'", '', open(file).read())
    out = [m[1].replace("\\'", "'").replace('\\\\', '\\') for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'", code)]
    out = [t for t in out if re.search(r'%\w', t) and ' ' in t]
    # The messages of the classes that this one is built on, or calls.
    for m in re.finditer(r'^use PHP_CodeSniffer\\(Standards\\[\w\\]+|Sniffs\\\w+)', code, re.M):
        out += texts(f"{src}/{m[1]}.php".replace('\\', '/'), seen)
    return out


rows = []
for n, name in enumerate(names):
    for t in dict.fromkeys(texts(path(name), set())):
        rows.append((n, t))
print('/// The messages of the original rules with a place for a value in them, by the number of their rule.')
print('/// Written by tools/gen_templates.py.')
print('namespace whiff\n')
print(f'pub const TEMPLATES: [(u8, str); {len(rows)}] = [')
for n, t in rows:
    print(f'    ({n}, r#"{t}"#),')
print(']')
