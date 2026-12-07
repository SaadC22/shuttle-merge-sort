"""
sorter.py - Merge Sort (implemented by hand) for the Shuttle Stop Crowd Ranking problem.

This module has NO dependency on Gradio, so the algorithm can be tested on its own
(see tests/test_sorter.py).

Data representation
-------------------
A shuttle stop is a tuple:   (stop_name: str, crowd_count: int)
A dataset is a Python list of those tuples, e.g.
    [("Library", 34), ("Stadium", 12), ("West Campus", 51)]

Rules followed (from the project guidelines)
--------------------------------------------
* No sorted(), list.sort(), or library sorting.  (sorted() is used ONLY in the tests,
  to check our answer.)
* No "x in list" membership shortcuts inside the algorithm - every comparison is
  written out explicitly.
"""

import random

# ---------------------------------------------------------------------------
# Limits used by input validation (kept small so the animation stays readable)
# ---------------------------------------------------------------------------
MIN_STOPS = 1
MAX_STOPS = 16
MAX_NAME_LENGTH = 25
MAX_CROWD = 999

# Generic stop names used by the random data generator (so the app is never
# hard-coded to a single example).
STOP_NAME_POOL = [
    "Library", "Student Centre", "West Campus", "Stadium", "Science Complex",
    "Residence North", "Residence South", "Engineering Hall", "Arts Building",
    "Gym", "Bus Terminal", "Health Centre", "Parking Lot B", "Downtown",
    "Bookstore", "Music Hall", "Lake Path", "Main Gate", "Hospital", "Market Square",
]


# ===========================================================================
# 1. INPUT PARSING + VALIDATION
# ===========================================================================
def parse_stops(text):
    """
    Turn the user's text box into a list of (name, count) tuples.

    Expected format: one stop per line ->  Stop name, crowd_count
    Blank lines are ignored.

    Returns (stops, errors):
        stops  - list of (str, int) tuples (empty if there were errors)
        errors - list of friendly error messages (empty if the input is valid)
    """
    errors = []
    stops = []
    seen_names = {}          # lower-case name -> line number (for duplicate check)

    if text is None or text.strip() == "":
        return [], ["The input is empty. Enter one stop per line, like:  Library, 34"]

    lines = text.splitlines()
    line_number = 0
    for raw_line in lines:
        line_number += 1
        line = raw_line.strip()
        if line == "":
            continue                                   # skip blank lines

        # Split on the LAST comma so the format is always "name, number".
        if line.count(",") == 0:
            errors.append(f"Line {line_number}: '{line}' needs a comma, e.g.  Library, 34")
            continue
        name_part, count_part = line.rsplit(",", 1)
        name = name_part.strip()
        count_text = count_part.strip()

        # --- check the name ---
        if name == "":
            errors.append(f"Line {line_number}: the stop name is missing.")
            continue
        if len(name) > MAX_NAME_LENGTH:
            errors.append(
                f"Line {line_number}: the name '{name}' is too long "
                f"(max {MAX_NAME_LENGTH} characters)."
            )
            continue

        # --- check the crowd count ---
        try:
            count = int(count_text)
        except ValueError:
            errors.append(
                f"Line {line_number}: '{count_text}' is not a whole number "
                f"(crowd counts must be integers like 0, 12, 40)."
            )
            continue
        if count < 0:
            errors.append(f"Line {line_number}: crowd count can't be negative ({count}).")
            continue
        if count > MAX_CROWD:
            errors.append(
                f"Line {line_number}: {count} people is more than the limit of {MAX_CROWD}."
            )
            continue

        # --- check for duplicates (dictionary lookup, no 'in' shortcut) ---
        key = name.lower()
        earlier_line = seen_names.get(key)
        if earlier_line is not None:
            errors.append(
                f"Line {line_number}: '{name}' is listed twice "
                f"(first on line {earlier_line}). Each stop should appear once."
            )
            continue
        seen_names[key] = line_number

        stops.append((name, count))

    # --- check the overall size ---
    if len(errors) == 0:
        if len(stops) < MIN_STOPS:
            errors.append("No stops were found. Enter at least one line like:  Library, 34")
        elif len(stops) > MAX_STOPS:
            errors.append(
                f"You entered {len(stops)} stops; the maximum is {MAX_STOPS} "
                f"so the animation stays readable."
            )

    if len(errors) > 0:
        return [], errors
    return stops, []


def stops_to_text(stops):
    """Convert a list of (name, count) back into the text-box format."""
    lines = []
    for name, count in stops:
        lines.append(f"{name}, {count}")
    return "\n".join(lines)


def random_stops(n, seed=None):
    """
    Generate n random shuttle stops (unique names, crowd counts 0-60).
    A few duplicate counts are likely, which is good for showing how ties are handled.
    """
    if n < MIN_STOPS:
        n = MIN_STOPS
    if n > MAX_STOPS:
        n = MAX_STOPS
    rng = random.Random(seed)
    names = rng.sample(STOP_NAME_POOL, n)      # picks n different names (not a sort)
    stops = []
    for name in names:
        stops.append((name, rng.randint(0, 60)))
    return stops


# ===========================================================================
# 2. MERGE SORT WITH STEP RECORDING
# ===========================================================================
def _comes_first(a, b, busiest_first):
    """
    Decide whether stop a should be placed before stop b.

    Using >= (or <=) means that on a TIE the stop from the LEFT half wins.
    The left half always holds the stops that came earlier in the original list,
    so ties keep their original order -> Merge Sort is STABLE.
    """
    if busiest_first:
        return a[1] >= b[1]
    return a[1] <= b[1]


def merge_sort_with_steps(stops, busiest_first=True):
    """
    Sort the stops with Merge Sort and record every step for the animation.

    Parameters
        stops          - list of (name, count) tuples (not modified)
        busiest_first  - True  -> descending crowd_count (rank for an extra shuttle)
                         False -> ascending crowd_count

    Returns (sorted_stops, steps, stats)
        sorted_stops - a NEW sorted list
        steps        - list of dicts, one per animation frame (see _snapshot)
        stats        - dict with the number of comparisons, splits and merges
    """
    work = list(stops)                 # working copy we sort in place
    steps = []
    stats = {"comparisons": 0, "splits": 0, "merges": 0}
    direction = "busiest first" if busiest_first else "quietest first"

    def snapshot(kind, message, lo=None, hi=None, mid=None, k=None,
                 left=None, right=None, compare=None):
        """Save a frame. 'work' is copied so later changes don't alter old frames."""
        steps.append({
            "kind": kind,              # start | split | compare | drain | merged | done
            "message": message,
            "array": list(work),
            "lo": lo, "hi": hi, "mid": mid,
            "k": k,                    # next position to fill during a merge
            "left": list(left) if left is not None else None,
            "right": list(right) if right is not None else None,
            "compare": compare,        # "left" / "right" = which front item wins
            "comparisons": stats["comparisons"],
        })

    def merge(lo, mid, hi):
        """Merge the sorted halves work[lo..mid] and work[mid+1..hi]."""
        # Copy the two halves out - these act like two waiting lines.
        left = work[lo:mid + 1]
        right = work[mid + 1:hi + 1]
        i = 0              # front of the left line
        j = 0              # front of the right line
        k = lo             # next slot to fill in the main list

        # PATTERN: repeatedly compare the two front items and move the winner.
        while i < len(left) and j < len(right):
            a = left[i]
            b = right[j]
            stats["comparisons"] += 1
            left_wins = _comes_first(a, b, busiest_first)

            if a[1] == b[1]:
                reason = (f"Tie ({a[1]} people each): keep the original order, "
                          f"so <b>{a[0]}</b> (left group) goes next.")
            elif left_wins:
                reason = f"<b>{a[0]}</b> ({a[1]}) goes next because it is {'busier' if busiest_first else 'quieter'}."
            else:
                reason = f"<b>{b[0]}</b> ({b[1]}) goes next because it is {'busier' if busiest_first else 'quieter'}."
            snapshot("compare",
                     f"Compare front of each group: <b>{a[0]}</b> ({a[1]}) vs "
                     f"<b>{b[0]}</b> ({b[1]}). {reason}",
                     lo, hi, mid, k, left[i:], right[j:],
                     "left" if left_wins else "right")

            # Place the winner into the next open slot.
            if left_wins:
                work[k] = a
                i += 1
            else:
                work[k] = b
                j += 1
            k += 1

        # One line is empty: the rest of the other line is already in order,
        # so it is copied over without any more comparisons.
        if i < len(left) or j < len(right):
            if i < len(left):
                leftovers = left[i:]
                side = "left"
            else:
                leftovers = right[j:]
                side = "right"
            names = ", ".join(s[0] for s in leftovers)
            snapshot("drain",
                     f"The other group is empty, so the remaining {side} stop(s) "
                     f"<b>{names}</b> are already in order and move straight over.",
                     lo, hi, mid, k, left[i:], right[j:], None)
            while i < len(left):
                work[k] = left[i]
                i += 1
                k += 1
            while j < len(right):
                work[k] = right[j]
                j += 1
                k += 1

        stats["merges"] += 1
        snapshot("merged",
                 f"Positions {lo + 1}-{hi + 1} are now sorted ({direction}).",
                 lo, hi, mid)

    def sort_range(lo, hi):
        """Recursive Merge Sort on work[lo..hi] (inclusive)."""
        if lo >= hi:                     # BASE CASE: 0 or 1 stop is already sorted
            return
        mid = (lo + hi) // 2             # DIVIDE: split in the middle
        stats["splits"] += 1
        snapshot("split",
                 f"Split positions {lo + 1}-{hi + 1} into "
                 f"{lo + 1}-{mid + 1} (left) and {mid + 2}-{hi + 1} (right).",
                 lo, hi, mid)
        sort_range(lo, mid)              # CONQUER: sort the left half
        sort_range(mid + 1, hi)          #          sort the right half
        merge(lo, mid, hi)               # COMBINE: merge the two sorted halves

    # ---- run it ----
    snapshot("start",
             f"Starting list of {len(work)} stop(s). Goal: rank them {direction}.")
    if len(work) > 0:
        sort_range(0, len(work) - 1)
    if len(work) <= 1:
        done_msg = "Only one stop, so it is already sorted - no comparisons needed."
    else:
        done_msg = (f"Done! {stats['comparisons']} comparisons, "
                    f"{stats['merges']} merges.")
    snapshot("done", done_msg, 0, len(work) - 1)
    return list(work), steps, stats


def merge_sort(stops, busiest_first=True):
    """Convenience wrapper: just the sorted list."""
    result, _steps, _stats = merge_sort_with_steps(stops, busiest_first)
    return result


# ===========================================================================
# 3. SOLVING THE PROBLEM: which stop gets the extra shuttle?
# ===========================================================================
def recommend_extra_shuttle(ranked_busiest_first):
    """
    Given stops ranked busiest-first, return a plain-language recommendation.
    Handles: no stops, everyone empty, and ties for the top spot.
    """
    if len(ranked_busiest_first) == 0:
        return "No stops to rank."
    top_name, top_count = ranked_busiest_first[0]
    if top_count == 0:
        return "Every stop is empty right now - no extra shuttle is needed."

    # Collect every stop tied with the busiest one (list is sorted, so ties are adjacent).
    tied = [top_name]
    idx = 1
    while idx < len(ranked_busiest_first) and ranked_busiest_first[idx][1] == top_count:
        tied.append(ranked_busiest_first[idx][0])
        idx += 1

    if len(tied) == 1:
        msg = f"Send the extra shuttle to **{top_name}** ({top_count} people waiting)."
        if len(ranked_busiest_first) > 1:
            second_name, second_count = ranked_busiest_first[1]
            msg += (f" The next busiest stop is {second_name} with {second_count}, "
                    f"{top_count - second_count} fewer.")
        return msg
    return (f"It's a tie: **{', '.join(tied)}** each have {top_count} people waiting. "
            f"Merge Sort is stable, so they stay in the order you entered them; "
            f"send the extra shuttle to **{top_name}** first (it was listed first).")
