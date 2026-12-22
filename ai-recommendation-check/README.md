# Does AI recommend my business?

Checks whether ChatGPT, Gemini and Google AI name your business when Malaysian buyers ask for what you sell, in English, Bahasa Malaysia and Chinese. You get a score, the competitors AI names instead, the websites AI relies on, and the 3 fixes that matter most.

**Read-only.** It never logs in to anything. You collect the AI answers yourself (about 30 to 40 minutes), so the result is honest.

## How it works
1. Tell the AI your business name, what you sell, your city, your buyers' languages and up to 5 competitors.
2. It writes 20 real buyer questions (find a provider, compare, price, problem, trust).
3. You ask each question in a new chat in ChatGPT and Gemini and paste the answers into `templates/answers-template.csv`.
4. It scores the answers and tells you what to fix first.

## Use it in Claude
1. Download this folder (`ai-recommendation-check`) as a .zip.
2. In Claude: Settings › Capabilities › Skills › Upload skill.
3. Say: "Check if AI recommends my business."

## Use it without Claude
- **ChatGPT:** copy the prompt in `CHATGPT-PROMPT.md`.
- **Python 3:** `python3 scripts/score_answers.py --answers answers.csv --brand "Your Name" --competitor "Competitor"`

## Files
- `SKILL.md`: instructions for the AI
- `references/question-patterns.md`: question patterns in English, BM and Chinese
- `templates/answers-template.csv`: where you paste the answers
- `scripts/score_answers.py`: the scoring (Python standard library only, no internet)

Licence: MIT. Made by [AI Agency Malaysia](https://aiagencymalaysia.my/resources/).
