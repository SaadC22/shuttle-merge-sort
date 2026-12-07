"""
Tests for sorter.py.  Run with:   python -m pytest -v

Python's built-in sorted() is used HERE ONLY, to check that our hand-written
Merge Sort gives the correct answer (allowed by the project guidelines).
sorted() is also stable, so it checks our tie handling too.
"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sorter import (  # noqa: E402
    MAX_STOPS, merge_sort, merge_sort_with_steps, parse_stops,
    random_stops, recommend_extra_shuttle,
)


def expected(stops, busiest_first=True):
    return sorted(stops, key=lambda s: s[1], reverse=False) if not busiest_first \
        else sorted(stops, key=lambda s: -s[1])


# ---------------- Merge Sort correctness ----------------
def test_typical_list_busiest_first():
    stops = [("Library", 34), ("Stadium", 12), ("West Campus", 51), ("Gym", 20)]
    assert merge_sort(stops) == [("West Campus", 51), ("Library", 34), ("Gym", 20), ("Stadium", 12)]


def test_typical_list_quietest_first():
    stops = [("Library", 34), ("Stadium", 12), ("West Campus", 51), ("Gym", 20)]
    assert merge_sort(stops, busiest_first=False) == expected(stops, False)


def test_single_stop():
    sorted_stops, steps, stats = merge_sort_with_steps([("Library", 5)])
    assert sorted_stops == [("Library", 5)]
    assert stats["comparisons"] == 0
    assert len(steps) >= 2          # start + done, so the slider always works


def test_two_stops():
    assert merge_sort([("A", 1), ("B", 9)]) == [("B", 9), ("A", 1)]


def test_already_sorted():
    stops = [("A", 50), ("B", 40), ("C", 30), ("D", 20), ("E", 10)]
    assert merge_sort(stops) == stops


def test_reverse_sorted():
    stops = [("A", 10), ("B", 20), ("C", 30), ("D", 40), ("E", 50)]
    assert merge_sort(stops) == expected(stops)


def test_all_equal_keeps_original_order():
    stops = [("A", 7), ("B", 7), ("C", 7), ("D", 7)]
    assert merge_sort(stops) == stops
    assert merge_sort(stops, busiest_first=False) == stops


def test_stability_with_ties():
    stops = [("Gym", 20), ("Library", 34), ("Residence North", 20), ("Downtown", 20)]
    # The three 20s must stay in input order: Gym, Residence North, Downtown
    assert merge_sort(stops) == [("Library", 34), ("Gym", 20), ("Residence North", 20), ("Downtown", 20)]


def test_zero_crowds():
    stops = [("A", 0), ("B", 3), ("C", 0)]
    assert merge_sort(stops) == [("B", 3), ("A", 0), ("C", 0)]


def test_input_list_is_not_modified():
    stops = [("A", 1), ("B", 2), ("C", 3)]
    copy = list(stops)
    merge_sort(stops)
    assert stops == copy


def test_random_lists_match_builtin_sorted():
    rng = random.Random(121)
    for _ in range(300):
        n = rng.randint(1, MAX_STOPS)
        stops = [(f"S{i}", rng.randint(0, 10)) for i in range(n)]   # small range -> many ties
        for busiest in (True, False):
            assert merge_sort(stops, busiest) == expected(stops, busiest)


def test_comparison_count_is_n_log_n_bounded():
    import math
    for n in range(1, MAX_STOPS + 1):
        stops = random_stops(n, seed=n)
        _s, _steps, stats = merge_sort_with_steps(stops)
        assert stats["comparisons"] <= n * math.ceil(math.log2(n)) if n > 1 else stats["comparisons"] == 0


def test_steps_start_and_end_correctly():
    stops = random_stops(8, seed=3)
    sorted_stops, steps, _ = merge_sort_with_steps(stops)
    assert steps[0]["kind"] == "start" and steps[0]["array"] == stops
    assert steps[-1]["kind"] == "done" and steps[-1]["array"] == sorted_stops


# ---------------- Input validation ----------------
def test_parse_valid_input_with_blank_lines_and_spaces():
    stops, errors = parse_stops("  Library , 34 \n\n Gym,20\n")
    assert errors == [] and stops == [("Library", 34), ("Gym", 20)]


def test_parse_empty():
    stops, errors = parse_stops("   \n  ")
    assert stops == [] and len(errors) == 1


def test_parse_missing_comma():
    _, errors = parse_stops("Library 34")
    assert "needs a comma" in errors[0]


def test_parse_not_a_number():
    _, errors = parse_stops("Library, lots")
    assert "not a whole number" in errors[0]


def test_parse_decimal_rejected():
    _, errors = parse_stops("Library, 3.5")
    assert "not a whole number" in errors[0]


def test_parse_negative():
    _, errors = parse_stops("Library, -4")
    assert "negative" in errors[0]


def test_parse_too_large():
    _, errors = parse_stops("Library, 5000")
    assert "limit" in errors[0]


def test_parse_missing_name():
    _, errors = parse_stops(", 12")
    assert "name is missing" in errors[0]


def test_parse_duplicate_name_case_insensitive():
    _, errors = parse_stops("Library, 3\nlibrary, 4")
    assert "listed twice" in errors[0]


def test_parse_too_many_stops():
    text = "\n".join(f"Stop {i}, {i}" for i in range(MAX_STOPS + 1))
    _, errors = parse_stops(text)
    assert "maximum" in errors[0]


def test_parse_reports_all_errors_at_once():
    _, errors = parse_stops("Library 3\nGym, x\nArts, -1")
    assert len(errors) == 3


def test_name_with_comma_uses_last_comma():
    stops, errors = parse_stops("Lot B, North, 12")
    assert errors == [] and stops == [("Lot B, North", 12)]


# ---------------- Random data + recommendation ----------------
def test_random_stops_unique_names_and_valid_counts():
    for n in range(1, MAX_STOPS + 1):
        stops = random_stops(n, seed=n)
        names = [s[0] for s in stops]
        assert len(stops) == n and len(set(names)) == n
        assert all(0 <= c <= 60 for _, c in stops)


def test_recommend_single_winner():
    msg = recommend_extra_shuttle([("West Campus", 51), ("Library", 34)])
    assert "West Campus" in msg and "17 fewer" in msg


def test_recommend_tie():
    msg = recommend_extra_shuttle([("A", 20), ("B", 20), ("C", 5)])
    assert "tie" in msg.lower() and "A, B" in msg


def test_recommend_all_empty():
    assert "no extra shuttle" in recommend_extra_shuttle([("A", 0), ("B", 0)]).lower()
