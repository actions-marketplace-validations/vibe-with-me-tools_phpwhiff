"""Write golden_tests.blood: small PHP files, what PHP_CodeSniffer says about them, and what phpcbf makes of them.

    python3 -I tools/gen_golden.py PHPCS_DIR tests > src/golden_tests.blood

The files in `tests/wordpress` need WordPressCS installed beside PHP_CodeSniffer.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

phpcs, folder = sys.argv[1:3]


def lit(s):
    out = '"'
    for c in s:
        out += {'"': '\\"', '\\': '\\\\', '\n': '\\n', '\r': '\\r', '\t': '\\t', '$': '$$'}.get(c, c)
    return out + '"'


print('/// Small files, what PHP_CodeSniffer says about them and what phpcbf makes of them. Written by tools/gen_golden.py from the folder `tests`.')
print('''namespace whiff

priv fn found_in(src: str, standard: str) -> Vec<str> needs { std.sys.Fs } fails { Trouble } {
    let o = Options {}
    let rules = Rules.new()
    let names = rules.standard(standard, mut o)?
    rules.finish(names, o)?
    let out: Vec<str> = []
    let results = [check_source("/code.php", bytes_of(src).to_vec(), rules, o)].to_vec()
    settle_classes(mut results)
    for m in results[0].messages {
        let level = if m.level == Level.Error { "error" } else { "warning" }
        out.push("${m.line}:${m.column} $level ${if m.fixable { "x" } else { "-" }} ${m.source} ${m.text}")
    }
    out
}

/// The code as `--fix` leaves it, and how many problems remain.
priv fn fixed_from(src: str, standard: str) -> (str, u64) needs { std.sys.Fs } fails { Trouble } {
    let o = Options { fix: true }
    let rules = Rules.new()
    let names = rules.standard(standard, mut o)?
    rules.finish(names, o)?
    let text = text_of(fix_source("/code.php", bytes_of(src).to_vec(), rules, o).text)
    let left = found_in(text, standard)?.len()
    (text, left)
}
''')
# The name of a file counts for some rules, so both programs see the same one.
path = os.path.join(tempfile.mkdtemp(), 'code.php')
wordpress = os.path.join(folder, 'wordpress')
plain = [n for n in sorted(os.listdir(folder)) if n.endswith('.php')]
jobs = [(std, folder, n) for std in ('PSR12', 'PSR2') for n in plain]
jobs += [(std, wordpress, n) for std in ('WordPress', 'WordPress-Core') for n in sorted(os.listdir(wordpress))]
for std, place, name in jobs:
    shutil.copyfile(os.path.join(place, name), path)
    raw = subprocess.run(['php', phpcs + '/bin/phpcs', '--standard=' + std, '--report=json', path], capture_output=True, stdin=subprocess.DEVNULL).stdout
    rows = [m for f in json.loads(raw)['files'].values() for m in f['messages']]
    lines = [f"{m['line']}:{m['column']} {m['type'].lower()} {'x' if m['fixable'] else '-'} {m['source']} {m['message']}" for m in rows]
    print(f'test "{std} {name}" {{')
    print(f'    let found = provide {{ std.sys.Fs.Empty }} {{ found_in({lit(open(path, newline="").read())}, "{std}")? }}')
    print('    let want: Vec<str> = [\n' + ''.join(f'        {lit(x)},\n' for x in lines) + '    ]')
    print('    assert std.text.join(found, "\\n") == std.text.join(want, "\\n")')
    print('}\n')
    before = open(path, newline='').read()
    subprocess.run(['php', phpcs + '/bin/phpcbf', '--standard=' + std, path], capture_output=True, stdin=subprocess.DEVNULL)
    after = open(path, newline='').read()
    raw = subprocess.run(['php', phpcs + '/bin/phpcs', '--standard=' + std, '--report=json', path], capture_output=True, stdin=subprocess.DEVNULL).stdout
    totals = json.loads(raw)['totals']
    print(f'test "{std} --fix {name}" {{')
    print(f'    let (text, left) = provide {{ std.sys.Fs.Empty }} {{ fixed_from({lit(before)}, "{std}")? }}')
    print(f'    assert text == {lit(after)}')
    print(f"    assert left == {totals['errors'] + totals['warnings']}")
    print('}\n')
