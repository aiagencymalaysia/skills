#!/usr/bin/env python3
"""Is this worth automating? (AI Agency Malaysia, MIT licence)

Reads a CSV of repetitive tasks and estimates, for each one:
hours and RM spent per month, a fit score (how well it suits automation),
monthly saving after running costs, and payback months on the build cost.

Read-only: it only reads the file you give it. No internet. Python 3.8+, standard library only.

Usage:
  python3 worth_check.py --tasks tasks.csv [--saving-share 70] [--out report.md]

--saving-share = the share of the time you expect automation to remove (default 70%).
A person still checks exceptions, so 100% is never assumed.
"""
import argparse, csv, io, sys
from pathlib import Path

COLS = {
    'task': 'task', 'times per month': 'n', 'minutes each': 'mins', 'staff hourly cost rm': 'rate',
    'error rate %': 'err', 'cost per error rm': 'errcost', 'same steps every time (yes/mostly/no)': 'rules',
    'data in digital form (yes/partly/no)': 'data', 'needs judgement (low/medium/high)': 'judge',
    'build cost rm': 'build', 'monthly running cost rm': 'run',
}
SCORE = {'rules': {'yes': 2, 'mostly': 1, 'no': 0}, 'data': {'yes': 2, 'partly': 1, 'no': 0},
         'judge': {'low': 2, 'medium': 1, 'high': 0}}

def num(x, default=0.0):
    try:
        return float(str(x).replace(',', '').replace('RM', '').replace('%', '').strip() or default)
    except ValueError:
        return default

def read(path):
    raw = Path(path).read_bytes()
    for enc in ('utf-8-sig', 'utf-16'):
        try:
            text = raw.decode(enc); break
        except UnicodeDecodeError:
            continue
    else:
        sys.exit(f'Cannot read {path}')
    out = []
    for r in csv.DictReader(io.StringIO(text)):
        row = {}
        for k, v in r.items():
            key = COLS.get((k or '').strip().lower())
            if key:
                row[key] = (v or '').strip()
        if row.get('task'):
            out.append(row)
    if not out:
        sys.exit('No tasks found. Use the columns in templates/tasks-template.csv.')
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--tasks', required=True)
    ap.add_argument('--saving-share', type=float, default=70)
    ap.add_argument('--out')
    a = ap.parse_args()
    share = max(0, min(a.saving_share, 95)) / 100

    res = []
    for r in read(a.tasks):
        n, mins, rate = num(r.get('n')), num(r.get('mins')), num(r.get('rate'))
        hours = n * mins / 60
        labour = hours * rate
        errors = n * num(r.get('err')) / 100 * num(r.get('errcost'))
        fit = sum(SCORE[k].get(r.get(k, '').lower(), 0) for k in SCORE)   # 0..6
        build, run = num(r.get('build')), num(r.get('run'))
        saving = (labour + errors) * share - run
        payback = build / saving if saving > 0 else None
        if fit <= 2:
            verdict = 'Not yet: fix the process or data first'
        elif saving <= 0:
            verdict = 'No: running cost is higher than the saving'
        elif payback is not None and payback <= 6 and fit >= 5:
            verdict = 'Yes: strong case'
        elif payback is not None and payback <= 12:
            verdict = 'Maybe: pilot a small part first'
        else:
            verdict = 'Probably not: payback over 12 months'
        res.append(dict(task=r['task'], hours=hours, cost=labour + errors, fit=fit, saving=saving,
                        build=build, payback=payback, verdict=verdict))

    res.sort(key=lambda x: (x['payback'] is None, x['payback'] or 0))
    rm = lambda v: f'RM {v:,.0f}'
    L = ['# Is this worth automating?\n',
         f'Assumes automation removes {share*100:.0f}% of the time and errors (a person still checks exceptions).\n',
         '| Task | Hours / month | Cost now / month | Fit (0–6) | Saving / month | Build cost | Payback | Verdict |',
         '|---|---:|---:|---:|---:|---:|---:|---|']
    for x in res:
        pb = f"{x['payback']:.1f} months" if x['payback'] is not None else '–'
        L.append(f"| {x['task']} | {x['hours']:.0f} | {rm(x['cost'])} | {x['fit']} | {rm(x['saving'])} | {rm(x['build'])} | {pb} | {x['verdict']} |")
    tot_h = sum(x['hours'] for x in res); tot_s = sum(max(x['saving'], 0) for x in res if x['verdict'].startswith(('Yes', 'Maybe')))
    L += ['', f'Total time on these tasks: **{tot_h:,.0f} hours a month**.',
          f'Saving from the "Yes" and "Maybe" tasks: **{rm(tot_s)} a month** after running costs.',
          '', 'Fit score: same steps every time (0–2) + data already digital (0–2) + low judgement needed (0–2).',
          'These are estimates from your own numbers. Check them with the people who do the work.']
    out = '\n'.join(L) + '\n'
    print(out)
    if a.out:
        Path(a.out).write_text(out, encoding='utf-8')

if __name__ == '__main__':
    main()
