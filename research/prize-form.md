# What the December Progress Prize form needs

Read on 25 December 2026 from the [form](https://docs.google.com/forms/d/e/1FAIpQLSf79zOCx905RYLP0LnlKZpOrlQfCu1oI7hApFwiQAPDJSwiew/viewform) and the [rules](https://scrollprize.org/prizes). Nothing was filled in or sent.

**Deadline:** 31 December 2026, 11:59pm Pacific.

## The form: 6 items

| # | Question | Required? | What you need |
|---|---|---|---|
| 1 | Your full name | Yes | Your real name |
| 2 | Individual or team, and who is on it | Yes | "Individual". Mention that you used Claude |
| 3 | Your display name on their Discord | No | You joined, so you can add it |
| 4 | URL of your open source or publicly available contribution | Yes | The GitHub link. **It must open for anyone**, so the repo has to be public first |
| 5 | What is your contribution? Four parts: (1) which scroll data you worked on, (2) how it substantially increases the chance of reading those scrolls or others, (3) what it enables that wasn't possible before, (4) what evidence you give | Yes | One written answer that covers all four |
| 6 | Terms and Conditions | Yes | Tick "Yes, I agree" |

**Email:** the form also shows a box, "Record my email address with my response". It sits under a "required" mark, so expect to share the email of the Google account you use.

There is no file upload. The report and charts must be reachable from the link.

## Facts for question 5
1. **Data:** PHerc. 1447 and PHerc. 0846A.
2. **How it helps:** with one labelled letter, blending was safer than normal tuning. It costs no extra training.
3. **What's new:** be careful here. Blending isn't new, and Jonathan8520 already blended on 0846A. New, as far as we found: comparing both over 1, 3 and all letters and four training lengths, with many seeds and rules locked in advance.
4. **Evidence:** 76 runs, three charts with every seed, the locked plans, and all bad runs.

## What the terms mean
- If you win, the method must be open source under a **permissive licence**. It doesn't have to be when you submit.
- A winner must send payment information within 30 days.
- The rules page doesn't mention an age limit. If you're under 18, ask the organisers how payment works. Not verified.

## What the judges ask for, and where we stand

| They want | We have |
|---|---|
| Numbers on real public data | Yes |
| Clear documentation | Partly. The main README is out of date |
| Something people can use, with usage examples | **No.** Our scripts repeat our tests. They aren't a tool |
| Before-and-after pictures on several scrolls | **Partly.** 1447 only |
| Works with standard formats | Partly. Pages are Zarr |
| Signs that people use it | **No** |
| Not a standalone evaluation tool, which they discourage | **Risk.** Right now it could look like one |

## Still to do before sending
- [ ] Matthias writes the report ([outline](report-outline.md))
- [ ] Add a licence file. MIT for our code would fit, with a note that label pictures stay CC BY-NC 4.0
- [ ] Update the main README
- [ ] Ask the organisers whether models tuned on non-commercial labels can be released
- [ ] Make the repo public, then open the link in a private browser window to check it
