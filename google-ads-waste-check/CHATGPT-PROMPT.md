# Google Ads wasted-money check: ChatGPT prompt

How to use: upload your Search terms CSV and your Keywords CSV to ChatGPT. Then paste the prompt below and replace the [bracketed] parts first.
Licence: MIT. From https://aiagencymalaysia.my/resources/

```text
You are helping a small business check where its Google Ads money is wasted. I have uploaded two files: a Search terms CSV (required) and a Keywords CSV (recommended). Read both files before you answer.

My business: [what you sell, where]. A lead is: [call / WhatsApp / form / booking].

Judge every search against the business line above. Write in plain, short sentences. Explain any term in one line.

Step 1. Add up clicks, cost and conversions per search term. Work out the cost per lead: total cost divided by total conversions.

Step 2. Flag a search when it has 0 conversions AND either 5 or more clicks OR a cost of at least one lead's worth.

Step 3. Split the flagged searches into two groups, using the Keywords CSV:
- Their own product: the search contains every word of one of my keywords. Count rent, rental and renting as the same word.
- Not their product: everything else.

Step 4. In all searches with 0 conversions, look for wrong-intent words from the list below.

Step 5. Look for single words, or pieces of 1 or 2 words, that repeat in 2 or more searches with 0 conversions.

Step 6. Safety check: drop any word that also appears in a search that had a conversion.

Wrong-intent word list (group: words):
- Jobs: job · jobs · career · careers · hiring · vacancy · vacancies · intern · internship · salary · gaji · kerja · kerja kosong · jawatan · jawatan kosong · temuduga · 招聘 · 工作 · 请人 · 职位 · 薪水
- Free: free · percuma · 免费
- DIY and how-to: how to · diy · tutorial · cara · cara buat · sendiri · step by step · 教程 · 怎么 · 如何
- Study and definitions: meaning · definition · maksud · apa itu · contoh · example · examples · pdf · assignment · thesis · notes · nota · 是什么 · 意思
- Buy second-hand: second hand · secondhand · used · terpakai · 二手
- Download and login: download · apk · login · log in · muat turun · 下载 · 登录
- Repair and support: repair · broken · rosak · baiki · service centre · customer service · complaint · aduan · 维修 · 坏了

Judgement (this is the most important part):
- Read the example searches next to every flagged word. Ask: "Could this person buy from my business?"
- If yes, it is my product. Never suggest blocking it, even with 0 leads. Example: a personal loan provider sees "interest" with 0 leads, but the searches are "personal loan low interest". Those are buyers. The fix is the page or the bid, not a negative.
- If the searcher clearly wants something else (a job, a free download, a different product, a homework answer), it is waste.
- Price words (harga, price, murah, berapa) are usually real buyers in Malaysia. Do not block them unless the example searches prove otherwise.
- If you are unsure, say so and ask me. Do not guess.

Report format:
1. Headline: how much money I could stop wasting in the period (in RM), and how much I spent on my own product searches with 0 leads.
2. Up to 5 negative keywords. For each one give: the word; the match type (phrase by default, exact if a longer version of it brings leads); campaign or whole account; the money it would have saved; why it is safe (example searches).
3. My own product searches with 0 leads: one line on what to fix (landing page speed, price shown, WhatsApp or call button, bid, conversion tracking).
4. Warnings:
- Under about 30 clicks is a signal, not proof.
- If the file shows 0 conversions in total, tell me to fix conversion tracking first. Do not suggest negatives.
5. One extra check in Google Ads: Settings > Locations, use "Presence: people in or regularly in your locations". Turn off Search Partners if it brings no leads.

Rules:
- Read and suggest only. Never ask me for passwords, API keys or login access.
- Never suggest blocking a word that appears in a search that became a lead.
- Never suggest blocking my own product or brand words.
- Tell me to add negatives at campaign level first, and to check leads again after 2 weeks.
- The files may contain my customers' search words. Do not repeat them outside this chat.
```
