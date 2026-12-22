# Google Ads wasted-money check

Finds the money your Google Ads spends on searches that never become leads, and suggests negative keywords that are safe to add. Built for Malaysian businesses: ringgit, and wrong-intent words in English, Bahasa Malaysia and Chinese (kerja kosong, percuma, cara buat sendiri, 二手 …).

**Read-only.** It reads the report you download from Google Ads. It never logs in to your account or changes anything.

## What you need
- Your **Search terms report** (last 90 days, CSV) from Google Ads
- Your **Keywords report** (CSV), recommended
- One sentence about what you sell and what counts as a lead

## Use it in Claude
1. Download this folder (`google-ads-waste-check`).
2. In Claude: Settings › Capabilities › Skills › Upload skill, and choose the folder as a .zip.
3. Start a chat, upload your two CSV files and say: "Check my Google Ads for wasted money. We sell … and a lead is …"

## Use it without Claude
- **ChatGPT:** copy the prompt in `CHATGPT-PROMPT.md` and upload your files.
- **Python 3:** `python3 scripts/waste_check.py --terms search_terms.csv --keywords keywords.csv`

## What you get
- Money you could stop wasting, in RM
- Up to 5 negative keywords with match type, the money each would have saved, and why it is safe
- Your own product searches that cost money but bring no leads, and what to fix
- Wrong-intent words and repeating words, with example searches

## Files
- `SKILL.md`: instructions for the AI
- `scripts/waste_check.py`: the check (Python standard library only, no internet)
- `references/negative-words-malaysia.md`: the word list. Edit it for your business.

Licence: MIT. Made by [AI Agency Malaysia](https://aiagencymalaysia.my/resources/).
