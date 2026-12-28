# Keep Building: How to Add the Next Case

**Where it goes:** the Featured projects section of my [Projects page](https://skyparado.github.io/portfolio/projects.html), as a new card after the ones already there.

## Steps

1. In the `portfolio` folder, run `git pull` so I start from the live version.
2. Write the three beats, one or two sentences each:

| Beat | Question | Where it goes on the card |
|---|---|---|
| Problem | What was wrong, and for whom? | The description |
| What I did | Which part was mine? | "My contribution" |
| What came of it | What number or result can I show? | The highlight line, then "Validation" |

3. Take one real screenshot of the work. Save it as a `.webp` about 960 pixels wide in `assets/projects/`.
4. In `projects.html`, copy the VibeCheck card and paste it at the end of Featured projects. Change the `id`, category, picture, alt text, year, three beats, tags and link.
5. Add one to the project count near the top of the page. It says 25 today.
6. Open the page on my laptop and at phone width. Click the link and the category filter.
7. Commit, push, and check the live page.

**Before I publish, I check:** every number matches its source, I have permission to show it, and my own part is clear.

## The next piece

**My FlyRank research paper: [Which web pages should an editor review first?](https://skyparado.github.io/FlyRankInternship/)**

It fits my claim about finding where data can go wrong, because the most useful part was catching a model that was seeing the answer.

- **Problem:** An editor may have time to review 50 pages out of thousands, and 60% of the visible pages were falling, so "review what is falling" does not narrow it down.
- **What I did:** I compared a plain rule with three models on 14,604 anonymized pages, tested only on clients the models had never seen, and removed every column that overlapped the outcome.
- **What came of it:** With at most 10 pages per client, the best model's first 50 held 46 real declines and the rule's held 38. Leaving the overlapping totals in would have lifted one model's score from 0.635 to 0.707 for the wrong reason.

**Picture:** the top 50 chart from the paper. **Category:** AI.

**Reminder:** Monday, December 28, 2026, 10:07 PM, scheduled in the Claude app.

## Keeping the context

I keep one Claude Project for the portfolio, with these files in it:

- [What Are You Proving?](what-are-you-proving.md), for the claim and who it is for
- [The Through-Line](through-line.md), for the page plan
- [Identity Kit](identity-kit.md), for fonts, colors and style
- [Images](images.md), for which pictures belong
- This note, for the steps

To start the next case, I open the Project, paste the three beats and the screenshot, and ask for the card.
