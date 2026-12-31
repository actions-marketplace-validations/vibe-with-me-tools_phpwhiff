"""Fix copies of the same files with phpcbf and phpwhiff and list every file that comes out different.

    python3 -I tools/compare_fix.py --phpcs PHPCS_DIR --whiff BINARY [--standard PSR12] [--jobs 4]
                                    [--sniffs A,B] [--alone] [--check] [--cache DIR] [--show 20] [--list FILE | PATH...]

The files themselves are only read. What phpcbf makes of them is kept in the folder --cache, if given, and used again.
With --check, PHP compiles every file that phpwhiff changed, before and after: the code has to be the same.
"""
import argparse
import collections
import concurrent.futures
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile

a = argparse.ArgumentParser()
a.add_argument('--phpcs', required=True)
a.add_argument('--whiff', required=True)
a.add_argument('--cache', help='keep what phpcbf makes of the files in this folder and use it again')
a.add_argument('--standard', default='PSR12')
a.add_argument('--sniffs', default='', help='run only these rules')
a.add_argument('--jobs', type=int, default=4)
a.add_argument('--batch', type=int, default=40)
a.add_argument('--alone', action='store_true', help='one file for each run of phpcbf: settings in one file leak into the next')
a.add_argument('--show', type=int, default=20, help='how many differences to print')
a.add_argument('--check', action='store_true', help='ask PHP whether fixed files still parse and mean the same')
a.add_argument('--extra', action='append', default=[])
a.add_argument('--list', help='a file with the paths to fix, one to a line')
a.add_argument('paths', nargs='*')
o = a.parse_args()
files = []
for x in ([x for x in open(o.list).read().split('\n') if x] if o.list else o.paths):
    x = os.path.realpath(x)
    if os.path.isdir(x):
        for folder, _, names in sorted(os.walk(x)):
            files += [os.path.join(folder, n) for n in sorted(names) if n.endswith(('.php', '.inc'))]
    else:
        files.append(x)
if not files:
    raise SystemExit('Name at least one PHP file or folder.')
options = ['--standard=' + o.standard, '--extensions=php,inc', '-q', *(['--sniffs=' + o.sniffs] if o.sniffs else []), *o.extra]
cbf = ['php', '-d', 'memory_limit=2G', os.path.join(o.phpcs, 'bin', 'phpcbf'), *options]
whiff = [o.whiff, '--fix', *options]
if o.cache:
    os.makedirs(o.cache, exist_ok=True)


def read(path):
    with open(path, 'rb') as f:
        return f.read()


def key(path):
    return hashlib.sha1(repr((o.standard, o.sniffs, o.extra, path)).encode() + read(path)).hexdigest()


def fix(command, paths):
    """What the program makes of each file: its new text, 'same' or 'failed'."""
    with tempfile.TemporaryDirectory() as top:
        copies = {}
        for p in paths:
            # Rules look at the names of files and folders too, so a copy keeps its whole path.
            c = top + p
            os.makedirs(os.path.dirname(c), exist_ok=True)
            shutil.copyfile(p, c)
            copies[p] = c
        try:
            run = subprocess.run(command + ['--report-width=1000', *copies.values()], stdin=subprocess.DEVNULL, capture_output=True, timeout=900)
        except subprocess.TimeoutExpired:
            return {p: 'failed' for p in paths} if len(paths) == 1 else None
        if run.returncode > 2:
            return {p: 'failed' for p in paths} if len(paths) == 1 else None
        text = run.stdout.decode('utf-8', 'replace')
        failed = set(re.findall(r'^(\S.*?) +FAILED TO FIX', text, re.M))
        out = {}
        for p, c in copies.items():
            new = read(c)
            out[p] = new if new != read(p) else 'failed' if c in failed else 'same'
        return out


def originals(paths):
    out = fix(cbf, paths)
    if out is None:
        half = len(paths) // 2
        return {**originals(paths[:half]), **originals(paths[half:])}
    for p, new in out.items() if o.cache else ():
        with open(os.path.join(o.cache, key(p)), 'wb') as f:
            f.write(b'+' + new if isinstance(new, bytes) else new.encode())
    return out


def kept(path):
    if not o.cache:
        return None
    try:
        new = read(os.path.join(o.cache, key(path)))
    except FileNotFoundError:
        return None
    return new[1:] if new[:1] == b'+' else new.decode()


def chunks(x, n):
    return [x[i:i + n] for i in range(0, len(x), n)]


with concurrent.futures.ThreadPoolExecutor(o.jobs) as pool:
    left = {p: k for p in files if (k := kept(p)) is not None}
    for part in pool.map(originals, chunks([p for p in files if p not in left], 1 if o.alone else o.batch)):
        left.update(part)
right = {}
for part in chunks(files, 1 if o.alone else 500):
    right.update(fix(whiff, part) or {p: 'failed' for p in part})

count = collections.Counter()
different = []
for p in files:
    l, r = left[p], right[p]
    if l == r:
        count['the same text' if isinstance(l, bytes) else 'nothing to change' if l == 'same' else 'neither can fix'] += 1
    else:
        what = 'phpcbf failed, phpwhiff did not' if l == 'failed' else 'phpwhiff failed, phpcbf did not' if r == 'failed' else 'different text'
        count[what] += 1
        different.append((p, what, l, r))
print(f'{o.standard}{" " + o.sniffs if o.sniffs else ""}: {len(files)} files')
for what, n in count.most_common():
    print(f'  {n:6} {what}')
for p, what, l, r in different[:o.show]:
    print(f'--- {p}: {what}')
    if what != 'different text':
        continue
    was = read(p)
    l, r = (was if x == 'same' else x for x in (l, r))
    lines = [x.decode('utf-8', 'replace').splitlines(keepends=True) for x in (l, r)]
    for line in list(difflib.unified_diff(*lines, 'phpcbf', 'phpwhiff', n=1))[2:14]:
        print('   ', repr(line)[1:-1][:200])


def compiled(paths):
    """The code that PHP makes of each file, without its lines and places."""
    run = subprocess.run(['php', '-n', '-d', 'zend_extension=opcache', '-d', 'opcache.enable_cli=1', '-d', 'opcache.file_update_protection=0', '-d', 'memory_limit=2G',
                          '-d', 'opcache.memory_consumption=1024', '-d', 'opcache.max_accelerated_files=100000', '-d', 'opcache.opt_debug_level=0x10000', '-d', 'error_reporting=0',
                          '-d', 'extension=tokenizer', '-d', 'short_open_tag=0', os.path.join(os.path.dirname(os.path.realpath(__file__)), 'same_code.php')],
                         input='\n'.join(paths).encode(), capture_output=True)
    out = {}
    for part in run.stderr.decode('utf-8', 'replace').split('\n@@@@ ')[1:]:
        path, _, text = part.partition('\n')
        if path not in paths:
            continue
        code, _, words = text.rpartition('\n@@words ')
        if not code and 'BROKEN ' in words:
            out[path] = ('broken', words[words.index('BROKEN ') + 7:].strip().split('\n')[0])
        elif code:
            code = re.sub(r'^ +; .*:\d+-\d+$', '', code, flags=re.M)
            code = re.sub(r':\d+\$[0-9a-f]+', '', code)
            if b'__LINE__' in read(path):
                code = re.sub(r'\bint\(\d+\)|string\("\d+"\)', 'a line', code)
            out[path] = ('fine', code.replace(path, 'FILE').replace(os.path.dirname(path), 'DIR'), json.loads(words.split('\n')[0]))
    missing = [p for p in paths if p not in out]
    if missing and len(paths) == 1:
        out[missing[0]] = ('broken', 'PHP stopped')
    elif missing:
        # One file stopped PHP; the rest get another go.
        out[missing[0]] = compiled(missing[:1])[missing[0]]
        out.update(compiled(missing[1:]) if missing[1:] else {})
    return out


# Rules that write code another way on purpose, as they do in phpcbf.
REWRITES = '''Generic.CodeAnalysis.EmptyPHPStatement,Modernize.FunctionCalls.Dirname,PEAR.Files.IncludingFile,Squiz.Classes.SelfMemberReference,
Universal.CodeAnalysis.ForeachUniqueAssignment,Universal.CodeAnalysis.NoDoubleNegative,Universal.CodeAnalysis.NoEchoSprintf,
Universal.CodeAnalysis.StaticInFinalClass,Universal.Operators.DisallowStandalonePostIncrementDecrement,WordPress.DateTime.CurrentTimeTimestamp,
WordPress.WP.CapitalPDangit,WordPress.WP.I18n'''.replace('\n', '')


def differs(x, y):
    """How the compiled code of two files differs."""
    if x[1] == y[1] and normal(x[2]) == normal(y[2]):
        return ''
    # White space that comes or goes between two tags is one more or one less thing to print.
    l, r = ([re.sub(r'\s+', '', w) for w in normal(z[2]) if w.split() != ['html']] for z in (x, y))
    m, n = (re.sub(r'^\d{4} ECHO string\("\s*"\)$|lines=\d+|\b\d{4}\b|\s+', '', z[1], flags=re.M) for z in (x, y))
    if l == r and m == n:
        return 'the same code, other white space in the HTML around it'
    return 'OTHER CODE'


def normal(words):
    """Names that mean the same however they are written; an import may do without its first backslash."""
    known = ('true', 'false', 'null', 'self', 'parent', 'int', 'bool', 'float', 'string', 'void', 'mixed', 'iterable', 'object', 'never')
    return [w.lower() if w.lower() in known else w.removeprefix('\\') for w in words]


def check(paths):
    out = []
    again = []
    with tempfile.TemporaryDirectory() as top:
        pairs = []
        for p in paths:
            both = [os.path.join(top, side + p) for side in ('a', 'b')]
            for path, text in zip(both, (read(p), right[p])):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'wb') as f:
                    f.write(text)
            pairs.append(both)
        code = compiled([x for pair in pairs for x in pair])
        for p, (before, after) in zip(paths, pairs):
            x, y = code[before], code[after]
            if x[0] == 'broken':
                out.append((p, 'was no valid PHP before', '') if y[0] == 'broken' else (p, 'valid PHP only since', ''))
            elif y[0] == 'broken':
                out.append((p, 'BROKEN', y[1]))
            elif (what := differs(x, y)) == 'OTHER CODE':
                again.append((p, x, before))
            else:
                out.append((p, what or 'the same code', ''))
        if again:
            # Without the rules that rewrite code, nothing may change.
            others = [o.whiff, '--fix', *options, '--exclude=' + REWRITES]
            texts = fix(others, [p for p, _, _ in again])
            afters = {}
            for p, _, _ in again:
                afters[p] = os.path.join(top, 'c' + p)
                os.makedirs(os.path.dirname(afters[p]), exist_ok=True)
                with open(afters[p], 'wb') as f:
                    f.write(texts[p] if isinstance(texts[p], bytes) else read(p))
            code = compiled(list(afters.values()))
            for p, x, _ in again:
                y = code[afters[p]]
                if y[0] == 'fine' and differs(x, y) != 'OTHER CODE':
                    out.append((p, 'code that a rule wrote another way on purpose', ''))
                else:
                    lines = [z[1].split('\n') + z[2] if z[0] == 'fine' else ['broken'] for z in (x, y)]
                    out.append((p, 'OTHER CODE', '\n'.join(list(difflib.unified_diff(*lines, n=0, lineterm=''))[2:10])))
    return out


if o.check:
    count = collections.Counter()
    odd = []
    changed = [p for p in files if isinstance(right[p], bytes)]
    with concurrent.futures.ThreadPoolExecutor(o.jobs) as pool:
        for part in pool.map(check, chunks(changed, 100)):
            for p, what, why in part:
                count[what] += 1
                if what.isupper():
                    odd.append((p, what, why))
    print(f'PHP on the {len(changed)} files that phpwhiff changed:')
    for what, n in count.most_common():
        print(f'  {n:6} {what}')
    for p, what, why in odd[:o.show]:
        print(f'--- {p}: {what}')
        print('    ' + why[:1500].replace('\n', '\n    '))
