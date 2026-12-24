---
name: rising-posts
description: Finds blog posts and pages Google is suddenly showing to more people, works out what they're being shown for, and says what to update while they're climbing. Use when someone has Google Search Console and asks which posts are taking off, what to update next, or why a post is getting more views.
---

# Rising Posts

A Claude skill by [xolovetee](https://xolovetee.com/?utm_source=github&utm_medium=readme&utm_campaign=rising-posts).

Google often starts showing a post more before the clicks arrive. That's the best time to update it. This finds those posts every week.

## What they need

- Google Search Console, set up on their site for at least two months
- A connection to it, or two exports. Never ask for a password.

Start by asking, in one message: "Has Google Search Console been running on your site for two months or more? Is it connected here, or can you share two exports? I'll show you how to get them."

## Get the numbers

Compare the last 28 days with the 28 days before that. Same length, always. The last two or three days aren't finished yet, so end both periods three days ago.

**With a connection:** pull pages with clicks, impressions and position for both periods.

**With exports:** in Search Console, open Performance, then Search results. Set the dates, open the Pages tab, and export as CSV. Do it for both periods, or use Compare to get both in one file. If a button has moved, look up Google's current help page.

```
python3 scripts/rising.py now.csv before.csv
```

`now.csv` is the newest 28 days, and `before.csv` is the 28 days before that. Run it from this skill's folder. Small site? Add `--min 20`.

## Look closer at the top five

For each one:

1. **What is it being shown for?** In Search Console, click the page, then open the Queries tab. Those are the real words people typed.
2. **Does the post answer that?** Open the post and read it. Is the answer near the top, in plain words?
3. **What's already ranking?** Search the phrase and open the first three results. What do they answer that this post doesn't?
4. **Is it real?** A news story, a season or one big share can cause a jump that's gone in a week. Say what you think it is and how sure you are.

## Say what to do

| What you see | What to try |
|---|---|
| Edge of page 1 (spot 8 to 20) | Answer the top search better, add what's missing, and link to it from their other posts |
| Seen a lot, clicked little | A clearer title and description that match what people typed |
| Shown for something the post barely covers | Add a section, or write a new post about it |
| Climbing, and already answers it well | Leave it alone. Link to it more. |
| Old facts, prices or screenshots | Update those first, then change the date |

## The report

```
# Rising posts: week of January 4, 2027

## Update this one first
Title and link
- Shown 1,200 > 5,400 times. Clicks 1 > 3. Spot 16 > 7.
- People typed: the top three searches
- Do this: one to three changes, each one specific

## Also rising
## Watch, don't touch
```

If nothing is rising, say that in one line. A quiet week is normal.

## Rules

- **You suggest. They decide.** Don't change or publish a post without a yes.
- **Never change a post's web address** while it's climbing.
- **Keep their stories and their voice.** Add answers, not filler.
- **No promises.** A better post can still drop. Say "this may help," never "this will rank."
- Write down what you changed and when, so next month you can tell if it worked.
