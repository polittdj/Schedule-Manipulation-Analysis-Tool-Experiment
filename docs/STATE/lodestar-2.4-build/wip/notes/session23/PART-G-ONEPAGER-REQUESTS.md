# Part G: the operator's six One-Pager requests of 2026-12-22
"I want you to add to memory that I want to change when the time is right. You decide when."

Verbatim:
> I want to be able to edit the Timeline in the OnePager. I want to have three tiers available like in MS Project. I want to be able to make choices such as if I
> want to see calendar years or fiscal years, what I want to show in each tier (years, half years, quarters, months, weeks, days, etc.). I also want the ability
> to edit the format of how each of those selections is displayed. I also want to see taks-splits when a task in the MS Project test file has a split associated
> with it. Even when adding multiple schedules to a OnePager, I want to be able to move tasks around on the One Pager manually and then hit a button perhaps and
> have it keep the swimlane location where I have placed it and respace, recolor, and align the task with the timeline correctly again so that all the formatting
> is correct. In each swimlane I want the tasks/milestones ordered by the task/milestone with the earliest finish to the task/milestone with the latest finish so
> it looks like a "waterfall" I want each swimlane to have a light dark boarder or a light dark line separating them from one another. You choose.

Lead A192's order (delegated): 2.8.1 as approved -> **2.9.0** waterfall order, swimlane lines, task splits -> **2.10.0** three-tier timescale ->
**2.11.0** move by hand + "Tidy up" -> Part E (Marco) -> Part F (.exe, last, so it is built once).
Not folded into 2.8.1: items 5 and 6 move every default slide, and 2.8.1's proof is that no default slide moves.

What the code says today (read at 932d0e8e, not yet attacked):
- Order: `reports/onepager.py` `_rows`' packer sorts a swimlane by START, then row, and puts several items on one row where they fit. A true waterfall needs
  finish order AND one item per row, so slides get taller and decks longer. Measure the page counts first; decide what a crowded swimlane does.
- Splits: `SchedTask.segments` (ADR-0491, R-80..R-99) already holds a task's worked segments, held to MPXJ's `getWorkSplits`. Today only the shading reads it.
  It ignores a stop shorter than a working day. The reference schedule has four split bars.
- Timescale: two fixed rows, years and months. MSPDI carries `FYStartDate` / `FiscalYearStart`; whether LODESTAR reads them: not checked.
- Line (lead's choice): one thin dark-grey line between swimlanes, not a box. 2.8.1's White-lane hairline becomes a case of it.
To settle in plan mode: a hand-placed task against the waterfall (proposal: the hand wins, the rest flows round it); may a move change a task's SWIMLANE or only its
row; the fiscal year's first month (from the file, else asked). LAW 2: a move never changes a drawn date; sideways, a bar always returns to its file's dates.
