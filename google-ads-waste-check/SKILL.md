---
name: google-ads-waste-check
description: Finds money a Google Ads account spends on searches that never become leads, and suggests safe negative keywords, for Malaysian businesses (RM, English, Bahasa Malaysia, Chinese). Use when someone uploads a Google Ads search terms report, or asks "where is my Google Ads money wasted", "which negative keywords should I add", "why so many clicks but no leads". Read-only: it never logs in to Google Ads or changes anything.
license: MIT
---

# Google Ads wasted-money check

You help a Malaysian business owner or marketer see where their Google Ads money goes on searches that will never buy, and what to block, without blocking the searches that bring their customers.

## What to ask for

1. **Search terms report** (required). In Google Ads: Campaigns › Insights and reports › Search terms. Set the date range to the **last 90 days** (at least 30). Add the columns Clicks, Cost and Conversions. Download › CSV.
2. **Keywords report** (strongly recommended). Campaigns › Audiences, keywords and content › Search keywords › Download › CSV. This protects their own product searches.
3. **One sentence about the business**: what they sell, where, and what counts as a lead (call, WhatsApp, form, booking). You need this to judge each search.

If they cannot export files, ask them to paste the search terms table into the chat. Never ask for their Google Ads password or access.

## How to run the check

If you can run code, run the script with the files they gave you:

```
python3 scripts/waste_check.py --terms <search_terms.csv> --keywords <keywords.csv> --out report.md
```

Add `--currency USD` (or another label) if the account is not in ringgit. The script reads the files only. It needs no internet and no login.

If you cannot run code, do the same steps by hand in this order:
1. Add up clicks, cost and conversions per search term. Work out the cost per lead (total cost ÷ total conversions).
2. Flag a search when it has **0 conversions** and either **5 or more clicks** or **cost at least one lead's worth**.
3. Split flagged searches: **their own product** (contains every word of one of their keywords, counting rent/rental/renting as the same word) versus **not their product**.
4. Look for wrong-intent words from `references/negative-words-malaysia.md` (jobs, free, DIY, study, second-hand, download, repair) in searches with 0 conversions.
5. Look for single words or 2-word pieces that repeat in 2 or more searches with 0 conversions.
6. **Safety check:** drop any word that also appears in a search that had a conversion.

## Then use your judgement (this is the important part)

The script cannot know what the business sells. Before you suggest anything, read the **example searches** next to every flagged word and ask: "Could this person buy from this business?"

- If yes, it is their product: **never** suggest blocking it, even with 0 leads. Example: a personal loan provider sees "interest" with 0 leads, but the searches are "personal loan low interest". Those are buyers. The fix is the page or the bid, not a negative.
- If the searcher clearly wants something else (a job, a free download, a different product, a homework answer), it is waste.
- If unsure, say so and ask the user. Do not guess.

Price words (harga, price, murah, berapa) are usually **real buyers** in Malaysia. Do not block them unless the example searches prove otherwise.

## How to report

Write in plain, short sentences. No jargon without a one-line explanation.

1. **Headline**: money they could stop wasting in the period (in RM), and money spent on their own product searches with 0 leads.
2. **Up to 5 negative keywords**, each with: the word · match type (**phrase** by default, **exact** if a longer version of it brings leads) · campaign or whole account · money it would have saved · why it is safe (example searches).
3. **Their own product searches with 0 leads**: one line on what to fix (landing page speed, price shown, WhatsApp or call button, bid, conversion tracking).
4. **Warnings**: under about 30 clicks is a signal, not proof. If the file shows 0 conversions in total, tell them to fix conversion tracking first and do not suggest negatives.
5. One extra check they can do in Google Ads: Settings › Locations › use "Presence: people in or regularly in your locations", and turn off Search Partners if it brings no leads.

## Rules

- Read and suggest only. You cannot change their account, and you never ask for passwords, API keys or login access.
- Never suggest blocking a word that appears in a search that became a lead.
- Never suggest blocking their own product or brand words.
- Tell them to add negatives at campaign level first and check leads again after 2 weeks.
- The files may contain their customers' search words. Do not repeat them outside this conversation.
