"""Check the same files with PHP_CodeSniffer and phpwhiff and list every difference.

    python3 -I tools/compare.py --phpcs PHPCS_DIR --whiff BINARY [--standard PSR12] [--jobs 4]
                                [--show 20] [--list FILE | PATH...]
"""
import argparse
import collections
import concurrent.futures
import hashlib
import json
import os
import subprocess
import tempfile

a = argparse.ArgumentParser()
a.add_argument('--phpcs', required=True)
a.add_argument('--whiff', required=True)
a.add_argument('--standard', default='PSR12')
a.add_argument('--jobs', type=int, default=4)
a.add_argument('--batch', type=int, default=60)
a.add_argument('--show', type=int, default=20)
a.add_argument('--list', help='a file with the paths to check, one to a line')
a.add_argument('--names', action='store_true', help='name every file that differs')
a.add_argument('--cache', help='keep the answers of PHP_CodeSniffer in this folder and use them again')
a.add_argument('--extra', action='append', default=[])
a.add_argument('--partial', action='store_true', help='let phpwhiff leave out the rules it lacks')
a.add_argument('--only', help='look only at messages whose code starts with one of these, between commas')
a.add_argument('paths', nargs='*')
o = a.parse_args()
files = []
# Both programs name a file by its whole path, so that is how it has to be asked for.
for x in ([x for x in open(o.list).read().split('\n') if x] if o.list else o.paths):
    x = os.path.realpath(x)
    if os.path.isdir(x):
        for folder, _, names in sorted(os.walk(x)):
            files += [os.path.join(folder, n) for n in sorted(names) if n.endswith(('.php', '.inc'))]
    else:
        files.append(x)
if not files:
    raise SystemExit('Name at least one PHP file or folder.')
wanted = tuple(o.only.split(',')) if o.only else ()
ours = [o.whiff] + (['--partial', '-q'] if o.partial else [])
cli = ['php', '-d', 'memory_limit=-1', os.path.join(o.phpcs, 'bin', 'phpcs')]


def report(cmd, chunk):
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as t:
        out = subprocess.run(cmd + ['--standard=' + o.standard, '--report=json', '--extensions=php,inc', *o.extra, *chunk],
                             stdin=subprocess.DEVNULL, capture_output=True)
    try:
        data = json.loads(out.stdout.decode('utf-8', 'replace'), strict=False)
    except ValueError:
        return None, out.stdout[:300] + out.stderr[:300]
    return data['files'], b''


def rows(info):
    out = []
    for m in info['messages']:
        if wanted and not m['source'].startswith(wanted + ('Internal.Exception',)):
            continue
        out.append((m['line'], m['column'], m['type'], m['source'], m['severity'], bool(m['fixable']), m['message']))
    return out


def work(chunk):
    key = hashlib.sha1(json.dumps([o.standard, o.extra, chunk]).encode()).hexdigest()
    kept = os.path.join(o.cache, key) if o.cache else ''
    if kept and os.path.exists(kept):
        left, bad = json.load(open(kept)), b''
    else:
        left, bad = report(cli, chunk)
        if kept and left is not None:
            json.dump(left, open(kept, 'w'))
    right, worse = report(ours, chunk)
    if left is None or right is None:
        if len(chunk) > 1:
            half = len(chunk) // 2
            return work(chunk[:half]) + work(chunk[half:])
        return [(chunk[0], None, bad + worse)]
    out = []
    for f in chunk:
        l, r = rows(left.get(f, {'messages': []})), rows(right.get(f, {'messages': []}))
        out.append((f, (l, r), b''))
    return out


def alone(f):
    """Check one file by itself: in PHP_CodeSniffer, settings and state of one file can leak into the next."""
    left, _ = report(cli, [f])
    right, _ = report(ours, [f])
    if left is None or right is None:
        return None
    return rows(left.get(f, {'messages': []})), rows(right.get(f, {'messages': []}))


def as_csv(cmd, f):
    out = subprocess.run(cmd + ['--standard=' + o.standard, '--report=csv', '--extensions=php,inc', *o.extra, f], stdin=subprocess.DEVNULL, capture_output=True)
    return out.stdout


chunks = [files[i:i + o.batch] for i in range(0, len(files), o.batch)]
same = differ = failed = total = order = leaked = broken = stopped = 0
kinds, samples = collections.Counter(), {}
with concurrent.futures.ThreadPoolExecutor(o.jobs) as pool:
    for result in pool.map(work, chunks):
        for f, pair, bad in result:
            if pair is None and as_csv(cli, f) == as_csv(ours, f):
                broken += 1
                same += 1
                continue
            if pair is None:
                failed += 1
                if failed <= 5:
                    print('FAILED', f, bad.decode('utf-8', 'replace')[:400])
                continue
            l, r = pair
            total += len(l)
            if l == r:
                same += 1
                continue
            if any(m[3] == 'Internal.Exception' for m in l):
                stopped += 1
                if o.names:
                    print('STOPPED', f)
                continue
            again = alone(f)
            if again and again[0] == again[1]:
                leaked += 1
                same += 1
                continue
            l, r = again or pair
            cl, cr = collections.Counter(l), collections.Counter(r)
            lost, added = list((cl - cr).elements()), list((cr - cl).elements())
            if not lost and not added:
                order += 1
                same += 1
                continue
            differ += 1
            if o.names:
                print('DIFFERS', f, len(lost), len(added), [m[3] for m in lost if m[3].startswith('Internal')])
            for sign, group in (('-', lost), ('+', added)):
                for m in group:
                    kinds[sign, m[3]] += 1
                    samples.setdefault((sign, m[3]), []).append((f, m))
print(f'{o.standard}: {len(files)} files, {total} messages')
print(f'  {same} files give the same result')
for n, text in ((order, 'of them with two messages for one place swapped'),
                (leaked, 'of them only when PHP_CodeSniffer checks them alone, and not after other files'),
                (broken, 'of them where the JSON of PHP_CodeSniffer is broken, so the CSV was compared'),):
    if n:
        print(f'    {n} {text}')
for n, text in ((stopped, 'files where PHP_CodeSniffer stopped with a PHP error'), (differ, 'files differ'), (failed, 'files could not be compared')):
    print(f'  {n} {text}')
for (sign, code), n in kinds.most_common(o.show):
    f, m = samples[sign, code][0]
    print(f'{sign}{n:6} {code}\n         {f}:{m[0]}:{m[1]} {"fixable " if m[5] else ""}{m[6][:220]!r}')
