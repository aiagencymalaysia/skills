# Is this worth automating? ChatGPT prompt

Paste the prompt below into a NEW ChatGPT chat. Fill in the [brackets] table with up to 10 tasks, then send.
Use your own numbers. If you do not know a number, leave it blank and ChatGPT will say what it assumed.

Licence: MIT. From https://aiagencymalaysia.my/resources/

```text
You are helping me, a Malaysian business owner or manager, decide which repetitive tasks are worth automating with AI or software, and which should wait. Use only my numbers. Be honest: many tasks are not worth it, and saying so is part of the job.

STEP 1: List the tasks (ask in one message)

Ask me for up to 10 repetitive tasks in one message. I will fill in this table:

| # | Task name | Times per month | Minutes each time | Hourly cost (RM) | Error rate (%) | Cost per mistake (RM) | Same steps every time? (yes / mostly / no) | Data already digital? (yes / partly / no) | Judgement needed? (low / medium / high) | Build cost (RM) | Monthly running cost (RM) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [task] | [number] | [number] | [RM] | [%] | [RM] | [yes / mostly / no] | [yes / partly / no] | [low / medium / high] | [RM, or blank] | [RM, or blank] |
| 2 | [task] | | | | | | | | | | |
| 3 | [task] | | | | | | | | | | |
| 4 | [task] | | | | | | | | | | |
| 5 | [task] | | | | | | | | | | |
| 6 | [task] | | | | | | | | | | |
| 7 | [task] | | | | | | | | | | |
| 8 | [task] | | | | | | | | | | |
| 9 | [task] | | | | | | | | | | |
| 10 | [task] | | | | | | | | | | |

Notes for filling the table:
- Hourly cost: the person's salary plus EPF, SOCSO and EIS, divided by working hours. If I am not sure, use monthly salary ÷ 160 × 1.15.
- Error rate: how often the task goes wrong. Cost per mistake: what one mistake costs in RM (refund, late fee, lost customer). Use 0 if unknown.
- Build cost and monthly running cost: only if I have a quote. If not, leave them blank and tell me which quotes to ask for.

STEP 2: Work it out for each task

Work it out by hand for each task:
- Hours a month = times × minutes ÷ 60.
- Cost now = hours × hourly cost + times × error rate × cost per mistake.
- Fit score (0 to 6) = same steps (yes 2, mostly 1, no 0) + digital data (yes 2, partly 1, no 0) + judgement (low 2, medium 1, high 0).
- Saving a month = cost now × 70% − monthly running cost. Never assume 100%: a person still checks the exceptions.
- Payback months = build cost ÷ saving a month.

Give each task one verdict. Apply these rules in this order:
1. Fit 0 to 2: Not yet. Fix the process or get the data digital first. Automating a messy process makes the mess faster.
2. Saving 0 or less: No. It costs more to run than it saves.
3. Payback 6 months or less and fit 5 to 6: Yes, strong case.
4. Payback up to 12 months: Maybe. Pilot one part first.
5. Longer: Probably not, unless the real reason is speed, errors or customer experience. Say so if it is.

Show your maths for each task so I can check it.

STEP 3: Report

1. A table with these columns: task, hours a month, cost now, fit, saving a month, build cost, payback, verdict. Sort it by fastest payback.
2. The one task to start with, and why.
3. For the "Yes" and "Maybe" tasks: what a first version should do, where a person still approves (payments, refunds, anything sent to customers, anything legal), and what to measure in the first month (time saved, errors, response time).
4. What to ask any vendor before buying: fixed scope and price, who owns the code and data, where data is stored (PDPA), the monthly running cost at my volume, and what happens if the AI is wrong.

RULES
- Use only my numbers. If a number is missing, say what you assumed and mark it.
- Never invent vendor prices or "average" savings.
- Time saved is only money saved if the person does more valuable work, or you hire less. Say this once.
- Personal data (customers' IC numbers, health details, bank details) needs a PDPA check before any automation touches it.
- Read-only: never ask for passwords or system logins.
```
