# Is this worth automating?

Helps a Malaysian business decide which repetitive tasks are worth automating with AI or software, using its own numbers. For each task you get hours and RM spent per month, a fit score, the monthly saving after running costs, payback months, and a plain verdict: yes, maybe, not yet, or no.

**Read-only.** It never logs in to anything. It only reads the numbers you give it.

## Use it in Claude
1. Download this folder (`automation-worth-check`) as a .zip.
2. In Claude: Settings › Capabilities › Skills › Upload skill.
3. Say: "Which of our tasks are worth automating?"

## Use it without Claude
- **ChatGPT:** copy the prompt in `CHATGPT-PROMPT.md`.
- **Python 3:** fill `templates/tasks-template.csv` (the rows in it are made-up examples), then run `python3 scripts/worth_check.py --tasks tasks.csv`

## Files
- `SKILL.md`: instructions for the AI
- `templates/tasks-template.csv`: one row per task (sample rows are made up)
- `scripts/worth_check.py`: the maths (Python standard library only, no internet)

Licence: MIT. Made by [AI Agency Malaysia](https://aiagencymalaysia.my/resources/).
