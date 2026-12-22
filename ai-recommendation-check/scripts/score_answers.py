#!/usr/bin/env python3
"""Does AI recommend my business? Score (AI Agency Malaysia, MIT licence).

Reads a CSV of AI answers you collected (columns: Question, Language, AI tool, Answer)
and scores how often your business is named, where it appears, which competitors
are named instead, and which websites the answers cite.

Read-only: it only reads the file you give it. No internet. Python 3.8+, standard library only.

Usage:
  python3 score_answers.py --answers answers.csv --brand "Smile Dental" --alias "smiledental.my"
                           [--competitor "Bright Dental" --competitor "Klinik Gigi Ceria"] [--out report.md]
"""
import argparse, csv, io, re, sys, collections
from pathlib import Path
from urllib.parse import urlparse

SOCIAL = ('facebook.com', 'instagram.com', 'tiktok.com', 'youtube.com', 'x.com', 'twitter.com', 'linkedin.com', 'xiaohongshu.com')
FORUM = ('reddit.com', 'lowyat.net', 'quora.com', 'carigold.com')
MAPS = ('google.com/maps', 'maps.google', 'maps.app.goo.gl', 'waze.com')
DIRECTORY = ('yelp', 'tripadvisor', 'foursquare', 'ringgitplus', 'propertyguru', 'iprice', 'mudah.my', 'recommend.my',
             'kaodim', 'jobstreet', 'booking.com', 'agoda', 'klook', 'trustpilot', 'clutch.co', 'goodfirms', 'yellowpages')

def read_rows(path):
    raw = Path(path).read_bytes()
    for enc in ('utf-8-sig', 'utf-16'):
        try:
            text = raw.decode(enc); break
        except UnicodeDecodeError:
            continue
    else:
        sys.exit(f'Cannot read {path}')
    delim = '\t' if text.splitlines()[0].count('\t') > text.splitlines()[0].count(',') else ','
    rows = [{(k or '').strip().lower(): (v or '').strip() for k, v in r.items()} for r in csv.DictReader(io.StringIO(text), delimiter=delim)]
    rows = [r for r in rows if r.get('answer')]
    if not rows:
        sys.exit('No answers found. The CSV needs the columns Question, Language, AI tool, Answer.')
    return rows

def names_pattern(names):
    parts = [re.escape(n.lower()) for n in names if n.strip()]
    return re.compile(r'(?<![a-z0-9])(' + '|'.join(parts) + r')(?![a-z0-9])') if parts else None

def first_pos(text, pat):
    m = pat.search(text) if pat else None
    return m.start() if m else None

def domains(text):
    out = set()
    for u in re.findall(r'https?://[^\s)\]>"\']+', text):
        h = urlparse(u).netloc.lower().removeprefix('www.') if hasattr(str, 'removeprefix') else urlparse(u).netloc.lower().replace('www.', '', 1)
        if h:
            out.add(h + ('/maps' if '/maps' in u else ''))
    return out

def kind(d, own):
    if own and any(o in d for o in own):
        return 'Your own website'
    if any(m in d for m in MAPS):
        return 'Google Maps / Waze'
    if any(s in d for s in SOCIAL):
        return 'Social media'
    if any(f in d for f in FORUM):
        return 'Forums'
    if any(x in d for x in DIRECTORY):
        return 'Directories, reviews, comparison'
    if 'wikipedia' in d or d.endswith('.gov.my') or '.gov.' in d:
        return 'Government / encyclopedia'
    return 'Other websites (often competitors or news)'

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--answers', required=True)
    ap.add_argument('--brand', required=True, help='your business name as customers write it')
    ap.add_argument('--alias', action='append', default=[], help='other spellings or your domain, e.g. smiledental.my (repeatable)')
    ap.add_argument('--competitor', action='append', default=[], help='a competitor name (repeatable)')
    ap.add_argument('--out')
    a = ap.parse_args()

    rows = read_rows(a.answers)
    you = names_pattern([a.brand] + a.alias)
    own_domains = [x.lower().removeprefix('www.') if hasattr(str, 'removeprefix') else x.lower() for x in a.alias if '.' in x]
    comps = {c: names_pattern([c]) for c in a.competitor}

    by = lambda key: collections.defaultdict(lambda: [0, 0])     # [named, total]
    tool, lang = by('tool'), by('lang')
    named, first, comp_count = 0, 0, collections.Counter()
    cite = collections.Counter(); cite_dom = collections.Counter()
    missed = []
    for r in rows:
        ans = r['answer'].lower()
        p = first_pos(ans, you)
        is_named = p is not None
        named += is_named
        others = [c for c, pat in comps.items() if first_pos(ans, pat) is not None]
        for c in others:
            comp_count[c] += 1
        if is_named and all(first_pos(ans, comps[c]) > p for c in others):
            first += 1
        for k, bucket in ((r.get('ai tool', '?') or '?', tool), (r.get('language', '?') or '?', lang)):
            bucket[k][0] += is_named; bucket[k][1] += 1
        for d in domains(r['answer']):
            cite_dom[d] += 1; cite[kind(d, own_domains)] += 1
        if not is_named:
            missed.append((r.get('question', ''), r.get('ai tool', ''), others))

    n = len(rows)
    pct = lambda x, y: f'{(100 * x / y):.0f}%' if y else '–'
    L = ['# Does AI recommend my business?\n',
         f'Business: **{a.brand}** · answers checked: {n}\n',
         '## Score',
         f'- **Named in {named} of {n} answers ({pct(named, n)}).**',
         f'- Named first (before any competitor you listed): {first} of {n} ({pct(first, n)}).']
    if comp_count:
        top = ', '.join(f'{c} {k}' for c, k in comp_count.most_common(5))
        L.append(f'- Competitors named (answers): {top}.')
    L.append('\n## By AI tool\n| AI tool | Named | Answers | Share |\n|---|---:|---:|---:|')
    for k, (x, y) in sorted(tool.items()):
        L.append(f'| {k} | {x} | {y} | {pct(x, y)} |')
    L.append('\n## By language\n| Language | Named | Answers | Share |\n|---|---:|---:|---:|')
    for k, (x, y) in sorted(lang.items()):
        L.append(f'| {k} | {x} | {y} | {pct(x, y)} |')
    L.append('\n## Where the answers get their information')
    if cite:
        tot = sum(cite.values())
        L.append('| Source type | Citations | Share |\n|---|---:|---:|')
        for k, v in cite.most_common():
            L.append(f'| {k} | {v} | {pct(v, tot)} |')
        L.append('\nMost cited websites: ' + ', '.join(f'{d} ({c})' for d, c in cite_dom.most_common(8)))
    else:
        L.append('No links found in the answers. Paste the full answer including its source links next time.')
    L.append('\n## Questions where you were NOT named')
    if missed:
        L.append('| Question | AI tool | Named instead |\n|---|---|---|')
        for q, t, o in missed[:20]:
            L.append(f'| {q} | {t} | {", ".join(o) or "–"} |')
    else:
        L.append('None. AI named you every time.')
    out = '\n'.join(L) + '\n'
    print(out)
    if a.out:
        Path(a.out).write_text(out, encoding='utf-8')

if __name__ == '__main__':
    main()
