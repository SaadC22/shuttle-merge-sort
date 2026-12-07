# Shuttle Stop Crowd Ranking: Merge Sort Visualizer

CISC 121 Project: a Gradio app that ranks campus shuttle stops by crowd size using a **hand-written Merge Sort**, and animates every split, comparison and merge so a non-expert can follow along.

> **Render link:** `TODO: paste your Render URL here`
> **GitHub repo:** `TODO: paste your repo URL here`

---

## Chosen Problem
**(2) Shuttle Stop Crowd Ranking.** You get a list of campus shuttle stops with crowd estimates `(stop_name, crowd_count)` and one extra shuttle to send. The app ranks the stops from busiest to quietest, says which stop should get the shuttle, and shows step by step how the ranking was built.

## Chosen Algorithm: Merge Sort
**Why it fits this problem:**
- **Stable ordering for ties.** Two stops often have the same crowd count, for example two stops with 20 people each. Merge Sort keeps tied stops in the order the user entered them, so the ranking is predictable and fair: the stop reported first stays first. Quick Sort is not stable.
- **Predictable cost.** Merge Sort always uses about *n·log₂ n* comparisons. Quick Sort can slow down to *n²* when the data is already ordered or has many ties, and crowd counts often have both.
- **Easy to explain visually.** "Split the list in half, sort each half, then merge two sorted waiting lines by comparing only their front stops" maps directly onto pictures of queues, which suits a shuttle problem.

**Preconditions / assumptions and how the app enforces them**

| Assumption | How it is enforced |
|---|---|
| Every stop has a name and a whole-number crowd count ≥ 0 | `parse_stops()` rejects missing names, non-integers (e.g. `3.5`, `lots`), negatives and counts over 999, with a line-specific error message |
| Each stop appears once | Duplicate names (case-insensitive) are rejected |
| List is small enough to animate (1–16 stops) | Larger lists are rejected with an explanation |
| Input does **not** need to be pre-sorted | Merge Sort works on any order; already-sorted and reverse-sorted lists are tested |

**What the user sees during the simulation**

| Colour | Meaning |
|---|---|
| Blue / Purple | The left and right halves of the current split or merge |
| Grey | Stops outside the part of the list being worked on right now |
| Orange chips | The **front** stop of each waiting group, which are the two being compared. The winner is labelled "goes next" |
| Dashed slot | An empty position waiting to be filled by the merge |
| Green | A stop placed in its sorted position for this merge |
| Gold | Final #1 stop, which gets the extra shuttle |

Every step also has a plain-English sentence, for example *"Compare Library (34) vs Downtown (29). Library goes next because it is busier."*, plus a running comparison counter.

## Demo
> TODO: add your own screenshots / GIF of the running app to `screenshots/`, then keep or rename these links.

![Input and first split](screenshots/01-split.png)
![Comparing during a merge](screenshots/02-compare.png)
![Final ranking and recommendation](screenshots/03-done.png)
![Input validation error](screenshots/04-error.png)

---

## Problem Breakdown & Computational Thinking

### Decomposition
1. **Read input:** parse the text box into `(name, count)` tuples, or generate random stops.
2. **Validate:** check format, numbers, duplicates and size. Report all errors at once.
3. **Divide:** split the range `lo..hi` at `mid = (lo + hi) // 2` until each piece has 1 stop (base case).
4. **Merge:** combine two sorted halves into one sorted range.
5. **Record:** save a snapshot after every split, comparison, leftover copy and finished merge.
6. **Display:** draw the selected snapshot as coloured bars plus the two waiting groups.
7. **Solve the problem:** show the final ranking table and recommend which stop gets the shuttle, handling ties and all-empty cases.

### Pattern Recognition
- **The same split repeats:** every range is cut in half recursively, the same way each time, until it holds one stop.
- **The same merge loop repeats:** compare the *front* of the left group with the *front* of the right group, move the winner into the next empty slot, and repeat until one group runs out. Then copy the leftovers without comparing.
- **Tie rule repeats:** on equal counts, the left stop always wins (`>=`), which keeps the sort stable.

### Abstraction
| Shown to the user | Hidden from the user |
|---|---|
| Which range is being split, and into which halves | Recursion call stack and Python index arithmetic |
| The two sorted waiting groups during a merge | The temporary `left` / `right` list copies as variables |
| Only the two front stops being compared, and who wins and why | Base-case calls on 1-element ranges (nothing happens there) |
| Empty slots filling up in order | Memory details: copying lists, `i`, `j`, `k` pointers |
| Comparison count, final ranking, recommendation | Internal step-recording dictionaries |

### Algorithm Design (input → process → output)
- **Input (GUI):** a textbox (`Stop name, crowd_count` per line), a **Random stops** button with a count slider, and a **Busiest first / Quietest first** radio button.
- **Process:** `parse_stops()` validates the input, then `merge_sort_with_steps()` sorts it and records each frame. `recommend_extra_shuttle()` picks the destination.
- **Output (GUI):** an animated bar chart (HTML) controlled by a **step slider**, **First / Prev / Next / Last** buttons and **Play**, plus a status line with counts, a recommendation and a final ranking table.

**Data types:** each stop is a `tuple[str, int]`, the dataset is a Python `list` of those tuples, and each animation frame is a `dict`.

### Flowchart

```mermaid
flowchart TD
    A([User enters stops or clicks Random]) --> B[Click 'Sort & visualize']
    B --> C{Input valid?<br/>commas, whole numbers 0-999,<br/>no duplicates, 1-16 stops}
    C -- No --> D[Show every error with its line number] --> A
    C -- Yes --> E[merge_sort_with_steps on 0..n-1]
    E --> F{Range has more<br/>than 1 stop?}
    F -- No --> G[Base case: already sorted]
    F -- Yes --> H[Split at mid<br/>record SPLIT step]
    H --> I[Sort left half] --> J[Sort right half]
    I -.recursive.-> F
    J -.recursive.-> F
    J --> K{Both groups<br/>non-empty?}
    K -- Yes --> L[Compare front stops<br/>record COMPARE step<br/>winner → next slot<br/>tie → left wins]
    L --> K
    K -- No --> M[Copy leftovers<br/>record DRAIN step]
    M --> N[Record MERGED step]
    N --> O[Record DONE step]
    O --> P[Show ranking table +<br/>extra-shuttle recommendation]
    P --> Q[User steps through frames<br/>slider / Prev / Next / Play]
```

---

## Steps to Run (local)
```bash
git clone <your-repo-url>
cd shuttle-merge-sort
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                    # then open http://localhost:7860
```
Run the tests (needs `pytest`): `pip install pytest && python -m pytest -v`

**Files**

| File | Purpose |
|---|---|
| `app.py` | Gradio interface and event handlers |
| `sorter.py` | Merge Sort with step recording, input validation, random data, recommendation (no Gradio dependency) |
| `visual.py` | Converts a step into the coloured bar-chart HTML |
| `tests/test_sorter.py` | 29 automated tests |
| `requirements.txt` | `gradio` |
| `render.yaml` | Render deployment settings |

**Data:** there is no fixed dataset. The app starts with an editable 8-stop example, and the **Random stops** button generates a new random set of 2–16 uniquely named stops with crowd counts from 0 to 60.

## Render Link
`TODO: paste your Render URL here`

Deploying: push this repo to GitHub. On Render, choose **New → Web Service** and connect the repo. Use build command `pip install -r requirements.txt` and start command `python app.py`, or use **New → Blueprint** to pick up `render.yaml`. The app reads Render's `$PORT` automatically. The free tier sleeps when idle, so the first visit can take about 30–60 s.

---

## Testing
Automated tests are in `tests/test_sorter.py` (**29 passed**). Python's `sorted()` appears **only in the tests**, to check the hand-written Merge Sort, as the guidelines allow. Because `sorted()` is stable, it also checks tie order.

| # | Test / input | Expected | Actual |
|---|---|---|---|
| 1 | Typical: Library 34, Stadium 12, West Campus 51, Gym 20 | West Campus, Library, Gym, Stadium | Pass |
| 2 | Same list, *Quietest first* | Stadium, Gym, Library, West Campus | Pass |
| 3 | **Edge:** a single stop | Unchanged, 0 comparisons, slider still works (≥2 steps) | Pass |
| 4 | **Edge:** two stops `A 1, B 9` | B, A | Pass |
| 5 | **Edge:** already sorted (50, 40, 30, 20, 10) | Unchanged | Pass |
| 6 | **Edge:** reverse sorted (10 … 50) | 50 … 10 | Pass |
| 7 | **Edge:** all equal (7, 7, 7, 7) | Original order kept (stable) | Pass |
| 8 | **Ties:** Gym 20, Library 34, Residence North 20, Downtown 20 | Library, Gym, Residence North, Downtown | Pass |
| 9 | **Edge:** zero crowds `A 0, B 3, C 0` | B, A, C | Pass |
| 10 | Original input list not modified | Unchanged after sorting | Pass |
| 11 | 300 random lists (1–16 stops, counts 0–10, many ties), both orders | Equal to `sorted()` | Pass (all 600 match) |
| 12 | Comparison count for n = 1…16 | ≤ n·⌈log₂ n⌉ | Pass |
| 13 | First and last animation frames | Start = input, Done = sorted output | Pass |
| 14 | Blank lines / extra spaces | Ignored / trimmed | Pass |
| 15 | **Bad input:** empty box | "The input is empty…" | Pass |
| 16 | **Bad input:** `Library 34` | "needs a comma" | Pass |
| 17 | **Bad input:** `Library, lots` and `Library, 3.5` | "not a whole number" | Pass |
| 18 | **Bad input:** `Library, -4` | "can't be negative" | Pass |
| 19 | **Bad input:** `Library, 5000` | "more than the limit of 999" | Pass |
| 20 | **Bad input:** `, 12` | "stop name is missing" | Pass |
| 21 | **Bad input:** `Library, 3` + `library, 4` | "listed twice" (case-insensitive) | Pass |
| 22 | **Bad input:** 17 stops | "maximum is 16" | Pass |
| 23 | Three bad lines at once | All 3 errors listed together | Pass |
| 24 | Name containing a comma `Lot B, North, 12` | Name `Lot B, North`, count 12 | Pass |
| 25 | Random generator, n = 1…16 | n unique names, counts 0–60 | Pass |
| 26 | Recommendation, clear winner | Names winner and margin over #2 | Pass |
| 27 | Recommendation, tie for top | Says it's a tie, lists the tied stops, picks first-entered | Pass |
| 28 | Recommendation, all stops 0 | "no extra shuttle is needed" | Pass |

**Manual GUI checks** (TODO: tick these yourself after running the app, and add screenshots):
- [ ] Example data → Sort → Prev / Next / First / Last / slider / Play all move through the steps
- [ ] Random stops with 2 and with 16 stops
- [ ] Bad input shows the error list and resets the visual
- [ ] Quietest-first order still recommends the busiest stop
- [ ] Works on the deployed Render link

---

## Author & Acknowledgment
- **Author:** TODO: your name, student number
- **Course:** CISC 121, Queen's University
- **Sources:** Gradio documentation (https://www.gradio.app/docs); VisuAlgo sorting visualizations (linked in the project guidelines) for inspiration on step-by-step display.
- **AI use:** TODO: describe honestly how you used AI tools (the project allows up to Level 4), e.g. which tool, which parts it helped with, and what you reviewed, tested or changed yourself.
