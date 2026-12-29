"""Time and memory of PHP_CodeSniffer and phpwhiff on the same folders, with the same answer.

    python3 -I tools/bench.py --phpcs PHPCS_DIR --whiff BINARY [--runs 5] FOLDER...

Prints the middle one of several runs. Memory is that of the largest process.
"""
import argparse
import os
import re
import statistics
import subprocess
import tempfile
import time

a = argparse.ArgumentParser()
a.add_argument('--phpcs', required=True)
a.add_argument('--whiff', required=True)
a.add_argument('--standard', default='PSR12')
a.add_argument('--runs', type=int, default=5)
a.add_argument('--slow-runs', type=int, default=3)
a.add_argument('folders', nargs='+')
o = a.parse_args()


def once(cmd):
    began = time.perf_counter()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
    out = p.stdout.read()
    _, status, use = os.wait4(p.pid, 0)
    p.returncode = os.waitstatus_to_exitcode(status)
    total = re.search(rb'A TOTAL OF .*', out)
    took = time.perf_counter() - began
    if p.returncode not in (0, 1, 2):
        raise SystemExit(f'{cmd} ended with {p.returncode}')
    return took, use.ru_utime + use.ru_stime, use.ru_maxrss / 1024, total[0].decode() if total else 'nothing found'


def many(cmd, runs):
    rows = [once(cmd) for _ in range(runs)]
    assert len({r[3] for r in rows}) == 1
    return [statistics.median(r[i] for r in rows) for i in range(3)] + [rows[0][3]]


php = ['php', '-d', 'memory_limit=4G', o.phpcs + '/bin/phpcs']
common = ['--standard=' + o.standard, '--report=summary', '--extensions=php', '-q']
cores = os.cpu_count()
print(f'{cores} cores, {o.standard}; seconds, processor seconds, MB')
for folder in o.folders:
    cache = tempfile.mktemp()
    rows = [
        ('PHP_CodeSniffer', php + common + ['--no-cache', folder], o.slow_runs),
        (f'PHP_CodeSniffer --parallel={cores}', php + common + ['--no-cache', f'--parallel={cores}', folder], o.slow_runs),
        ('PHP_CodeSniffer, nothing changed since the last run', php + common + ['--cache=' + cache, folder], o.slow_runs),
        ('phpwhiff --parallel=1', [o.whiff] + common + ['--parallel=1', folder], o.runs),
        ('phpwhiff', [o.whiff] + common + [folder], o.runs),
    ]
    print('\n' + folder)
    subprocess.run(rows[2][1], capture_output=True)
    answers = set()
    for name, cmd, runs in rows:
        wall, cpu, mb, total = many(cmd, runs)
        answers.add(total)
        print(f'  {name:52} {wall:8.3f} {cpu:8.3f} {mb:7.0f}')
    print('  ' + (' / '.join(sorted(answers))))
    if os.path.exists(cache):
        os.remove(cache)
