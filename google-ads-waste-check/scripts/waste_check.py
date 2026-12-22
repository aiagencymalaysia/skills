#!/usr/bin/env python3
"""Google Ads wasted-money check (AI Agency Malaysia, MIT licence).

Reads a Google Ads *search terms* export (CSV) and, optionally, your *keywords*
export, and writes a plain-English report of money spent on searches that never
became a lead, with safe negative-keyword suggestions.

Read-only: it only reads the files you give it. No internet, no Google Ads login,
no changes to your account. Python 3.8+, standard library only.

Usage:
  python3 waste_check.py --terms search_terms.csv [--keywords keywords.csv]
                         [--min-clicks 5] [--top 10] [--out report.md]
"""
import argparse, csv, io, re, sys, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- reading CSVs
def read_table(path):
    """Return list of dict rows from a Google Ads export (UTF-8 or UTF-16, comma or tab,
    with or without the 2 title lines Google Ads puts above the header)."""
    raw = Path(path).read_bytes()
    for enc in ('utf-8-sig', 'utf-16'):
        try:
            text = raw.decode(enc); break
        except UnicodeDecodeError:
            continue
    else:
        sys.exit(f'Cannot read {path}: unknown text encoding')
    lines = text.splitlines()
    head = next((i for i, l in enumerate(lines[:15]) if re.search(r'(^|[",\t])(search term|keyword)([",\t]|$)', l, re.I)), None)
    if head is None:
        sys.exit(f'{path}: no "Search term" or "Keyword" column found in the first 15 lines')
    delim = '\t' if lines[head].count('\t') > lines[head].count(',') else ','
    rows = list(csv.DictReader(io.StringIO('\n'.join(lines[head:])), delimiter=delim))
    return [{(k or '').strip().lower(): (v or '').strip() for k, v in r.items()} for r in rows]

def col(row, *names):
    for n in names:
        if n in row:
            return row[n]
    return ''

def num(s):
    s = re.sub(r'[^\d.\-]', '', s or '')
    try:
        return float(s) if s not in ('', '-', '.') else 0.0
    except ValueError:
        return 0.0

def is_total(term):
    return term.lower().startswith(('total', '--')) or term == ''

# ---------------------------------------------------------------- words
TOKEN = re.compile(r"[a-z0-9][a-z0-9'&.+-]*|[\u3400-\u9fff]+", re.I)
def tokens(s):
    return [t.lower().strip(".'") for t in TOKEN.findall(s.lower())]

def stem(w):
    """Light English stemming so 'rentals', 'rental', 'renting' and 'rent' count as one word."""
    for suf in ('ings', 'ing', 'als', 'al', 'es', 's'):
        if len(w) > len(suf) + 3 and w.endswith(suf) and not re.search(r'[\u3400-\u9fff]', w):
            return w[:-len(suf)]
    return w

STOP = set('''a an the and or of for to in on at by with from my me i you your our is are be can do does what which
who how near me best top cheap price prices cost murah harga dan di ke untuk yang dengan dari ini itu atau ada
sg my kl malaysia singapore where when why 的 和 在'''.split())

def load_lexicon():
    """Intent groups from references/negative-words-malaysia.md (lines like '- word')."""
    groups, cur = {}, None
    for line in (HERE.parent / 'references' / 'negative-words-malaysia.md').read_text(encoding='utf-8').splitlines():
        if line.startswith('## '):
            cur = line[3:].strip(); groups[cur] = []
        elif cur and line.startswith('- '):
            groups[cur] += [w.strip().lower() for w in line[2:].split('·') if w.strip()]
    return groups

def has_word(term, word):
    if re.search(r'[\u3400-\u9fff]', word):
        return word in term                       # Chinese: no spaces, substring match
    return re.search(r'(?<![a-z0-9])' + re.escape(word) + r'(?![a-z0-9])', term) is not None

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--terms', required=True, help='Search terms report export (CSV)')
    ap.add_argument('--keywords', help='Keywords report export (CSV), to protect your own keywords')
    ap.add_argument('--min-clicks', type=int, default=5, help='clicks with 0 leads before a term is flagged (default 5)')
    ap.add_argument('--top', type=int, default=10, help='how many suggestions to list (default 10)')
    ap.add_argument('--currency', help='currency label if the export has no currency column (default RM)')
    ap.add_argument('--out', help='write the report to this file as well as the screen')
    a = ap.parse_args()

    # 1. aggregate search terms (one term can appear in many campaigns / match types)
    T = collections.defaultdict(lambda: {'clicks': 0.0, 'cost': 0.0, 'conv': 0.0, 'impr': 0.0, 'campaigns': set()})
    currency = ''
    for r in read_table(a.terms):
        term = col(r, 'search term').lower()
        if is_total(term):
            continue
        t = T[term]
        t['clicks'] += num(col(r, 'clicks')); t['impr'] += num(col(r, 'impr.', 'impressions'))
        t['cost'] += num(col(r, 'cost')); t['conv'] += num(col(r, 'conversions', 'conv.', 'all conv.'))
        if col(r, 'campaign'):
            t['campaigns'].add(col(r, 'campaign'))
        currency = currency or col(r, 'currency code', 'currency')
    if not T:
        sys.exit('No search terms found. Export the "Search terms" report from Google Ads as CSV.')
    cur = (a.currency or currency or 'RM').replace('MYR', 'RM')
    money = lambda x: f'{cur} {x:,.2f}'

    total_cost = sum(t['cost'] for t in T.values()); total_conv = sum(t['conv'] for t in T.values())
    total_clicks = sum(t['clicks'] for t in T.values())
    cpl = total_cost / total_conv if total_conv else None
    avg_cpc = total_cost / total_clicks if total_clicks else 0
    cost_bar = cpl if cpl else avg_cpc * a.min_clicks          # "spent about one lead's worth"

    # 2. your own keywords = never block
    own = []
    if a.keywords:
        for r in read_table(a.keywords):
            k = re.sub(r'[\[\]"+]', '', col(r, 'keyword', 'search keyword')).lower().strip()
            if k and not is_total(k):
                own.append(k)
    own_words = {stem(w) for k in own for w in tokens(k)}
    def is_core(term):                              # term contains every word of one of your keywords
        tw = {stem(w) for w in tokens(term)}
        return any({stem(w) for w in tokens(k)} <= tw for k in own if 0 < len(tokens(k)) <= 4)

    converting = [term for term, t in T.items() if t['conv'] > 0]
    def safe(word):                                 # never seen in a search that became a lead
        return not any(has_word(term, word) for term in converting)

    zero = {term: t for term, t in T.items() if t['conv'] == 0}
    flagged = {term: t for term, t in zero.items() if t['clicks'] >= a.min_clicks or t['cost'] >= cost_bar}
    core0 = {term: t for term, t in flagged.items() if is_core(term)}
    waste = {term: t for term, t in flagged.items() if term not in core0}

    # 3. intent groups (jobs, free, DIY, second-hand ...)
    lex = load_lexicon(); groups = []
    for g, words in lex.items():
        hit = collections.defaultdict(lambda: [0.0, 0.0, []])
        for term, t in zero.items():
            for w in words:
                if has_word(term, w) and stem(w) not in own_words:
                    h = hit[w]; h[0] += t['cost']; h[1] += t['clicks']; h[2].append(term)
        for w, (c, k, terms) in hit.items():
            groups.append((g, w, c, k, terms, safe(w)))
    groups.sort(key=lambda x: -x[2])

    # 4. repeating words: 1-2 word pieces in >= 2 zero-lead searches
    grams = collections.defaultdict(lambda: [0.0, 0.0, set()])
    for term, t in zero.items():
        tk = [w for w in tokens(term)]
        for n in (1, 2):
            for i in range(len(tk) - n + 1):
                g = ' '.join(tk[i:i + n])
                if any(w in STOP or stem(w) in own_words or w.isdigit() for w in tk[i:i + n]):
                    continue
                grams[g][0] += t['cost']; grams[g][1] += t['clicks']; grams[g][2].add(term)
    rep = sorted(((g, c, k, s) for g, (c, k, s) in grams.items() if len(s) >= 2 and safe(g)), key=lambda x: -x[1])

    # ---------------------------------------------------------------- report
    blockable = sum(t['cost'] for t in waste.values())
    bar_note = "one lead's worth" if cpl else f'{a.min_clicks}x your average click'
    L = []
    L.append('# Google Ads wasted-money check\n')
    L.append(f'Searches checked: {len(T):,} · total spend {money(total_cost)} · leads {total_conv:,.0f}'
             + (f' · cost per lead {money(cpl)}' if cpl else ' · no leads recorded (check conversion tracking first)'))
    L.append(f'Rule: a search is flagged when it got {a.min_clicks}+ clicks, or spent {money(cost_bar)}+ '
             f'({bar_note}), and never became a lead.\n')
    L.append('## Headline')
    if a.keywords:
        L.append(f'- **Money you could stop wasting:** {money(blockable)} on {len(waste)} searches that are not your product.')
    else:
        L.append(f'- **Searches that spent money with 0 leads:** {money(blockable)} on {len(waste)} searches. Without your keywords file, '
                 'some of these may be your own product: check each one before blocking.')
    L.append(f'- **Your own product searches with 0 leads:** {money(sum(t["cost"] for t in core0.values()))} on {len(core0)} searches. '
             'Do NOT block these: fix the landing page, the bid or the tracking.' if a.keywords else
             '- Add `--keywords` (your keywords export) so your own product searches are protected and checked separately.')
    if not converting:
        L.append('- ⚠️ No search in this file became a lead, so the safety check cannot protect any word. Fix tracking before blocking anything.')

    L.append('\n## 1. Searches to consider blocking')
    if waste:
        L.append('| Search | Clicks | Cost | Campaigns |\n|---|---:|---:|---|')
        for term, t in sorted(waste.items(), key=lambda x: -x[1]['cost'])[:a.top]:
            L.append(f'| {term} | {t["clicks"]:.0f} | {money(t["cost"])} | {", ".join(sorted(t["campaigns"]))[:60]} |')
    else:
        L.append('None above the rule. Good.')

    if a.keywords:
        L.append('\n## 2. Your own product searches with 0 leads (never block)')
        if core0:
            L.append('| Search | Clicks | Cost |\n|---|---:|---:|')
            for term, t in sorted(core0.items(), key=lambda x: -x[1]['cost'])[:a.top]:
                L.append(f'| {term} | {t["clicks"]:.0f} | {money(t["cost"])} |')
            L.append('These people searched for exactly what you sell. If they click and do not enquire, check the landing page '
                     '(speed, price shown, WhatsApp/call button), the bid, and that the lead form is tracked.')
        else:
            L.append('None. Your product searches are bringing leads.')

    L.append('\n## 3. Wrong-intent words (jobs, free, DIY, second-hand …)')
    if groups:
        L.append('| Word | Group | Cost | Clicks | Searches | Safe to block? | Example searches |\n|---|---|---:|---:|---:|---|---|')
        for g, w, c, k, terms, ok in groups[:a.top]:
            ex = ', '.join(sorted(terms, key=lambda x: -T[x]['cost'])[:3])
            L.append(f'| {w} | {g} | {money(c)} | {k:.0f} | {len(terms)} | {"✅ yes" if ok else "❌ no, appears in a search that became a lead"} | {ex} |')
    else:
        L.append('No wrong-intent words found.')

    L.append('\n## 4. Repeating words in searches with 0 leads')
    L.append('Small amounts spread over many searches are often the real leak.')
    if rep:
        L.append('| Word(s) | Cost | Clicks | In how many searches | Example searches |\n|---|---:|---:|---:|---|')
        for g, c, k, s in rep[:a.top]:
            ex = ', '.join(sorted(s, key=lambda x: -T[x]['cost'])[:3])
            L.append(f'| {g} | {money(c)} | {k:.0f} | {len(s)} | {ex} |')
    else:
        L.append('None found.')

    L.append('\n## Suggested negative keywords (you decide, nothing is changed)')
    floor = max(avg_cpc * 2, 0.01)                 # ignore words that cost almost nothing
    sug = [(w, c) for g, w, c, k, terms, ok in groups if ok and c >= floor][:5]
    sug += [(g, c) for g, c, k, s in rep if c >= floor and g not in dict(sug)][:5 - len(sug)]
    if sug:
        for w, c in sug:
            L.append(f'- **{w}** · phrase match · would have saved about {money(c)} in this period')
        L.append('\nAdd them as **phrase match** negatives at campaign level first. Check after 2 weeks that leads did not drop.')
    else:
        L.append('Nothing safe to suggest. Your search terms look clean.')

    L.append('\n## Before you block anything')
    L.append('- Under ~30 clicks is a signal, not proof. Use at least 90 days of data.')
    L.append('- Never block a word that appears in a search that became a lead (the ✅ column checks this).')
    L.append('- Price words (harga, price, murah) are often real buyers. They are not blocked by default.')
    L.append('- Also check: Settings › Locations › "Presence" (people IN your area), and turn off Search Partners if they have no leads.')
    out = '\n'.join(L) + '\n'
    print(out)
    if a.out:
        Path(a.out).write_text(out, encoding='utf-8')

if __name__ == '__main__':
    main()
