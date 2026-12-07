"""
app.py - Shuttle Stop Crowd Ranking with a step-by-step Merge Sort visualizer.

CISC 121 Project. Run locally with:   python app.py
On Render the start command is the same; the port comes from the PORT variable.

The algorithm lives in sorter.py, the drawing code in visual.py.
This file only wires the pieces to a Gradio interface.
"""

import os
import gradio as gr

from sorter import (
    MAX_STOPS, merge_sort, merge_sort_with_steps, parse_stops,
    random_stops, recommend_extra_shuttle, stops_to_text,
)
from visual import placeholder_html, render_step

EXAMPLE_TEXT = """Library, 34
Stadium, 12
West Campus, 51
Gym, 20
Bus Terminal, 47
Residence North, 20
Science Complex, 8
Downtown, 29"""

INSTRUCTIONS = f"""
# Shuttle Stop Crowd Ranking: Merge Sort Visualizer
**Problem:** a few campus shuttle stops are crowded and there is **one extra shuttle**.
Rank the stops by how many people are waiting so dispatch knows where to send it.

**How to use it**
1. Type one stop per line as `Stop name, crowd_count` (whole numbers 0–999, up to {MAX_STOPS} stops),
   or click **Random stops** for a new dataset.
2. Press **Sort & visualize**.
3. Step through the Merge Sort with **Prev / Next**, drag the slider, or press **Play**.
"""


# ---------------------------------------------------------------------------
# Event handlers
# ---------------------------------------------------------------------------
def make_random(n):
    """Fill the text box with n random stops."""
    return stops_to_text(random_stops(int(n)))


def run_sort(text, order):
    """Validate input, run Merge Sort, and prepare everything the UI shows."""
    busiest_first = order == "Busiest first"
    stops, errors = parse_stops(text)

    if len(errors) > 0:
        # Show every problem at once so the user can fix them together.
        error_md = "### Please fix your input\n" + "\n".join("- " + e for e in errors)
        return (
            [], busiest_first,                                     # states
            gr.update(value=0, maximum=1, interactive=False),      # slider
            placeholder_html(), error_md,
            [], "",                                                # table, recommendation
        )

    sorted_stops, steps, stats = merge_sort_with_steps(stops, busiest_first)

    # Final ranking table
    table = []
    rank = 1
    for name, count in sorted_stops:
        table.append([rank, name, count])
        rank += 1

    # The recommendation always uses the busiest-first ranking,
    # even if the user chose to display quietest first.
    busiest_ranking = sorted_stops if busiest_first else merge_sort(stops, True)
    recommendation = "### Recommendation\n" + recommend_extra_shuttle(busiest_ranking)

    status = (f"Sorted **{len(stops)}** stop(s) {order.lower()} using **Merge Sort**: "
              f"{stats['comparisons']} comparisons, {stats['splits']} splits, "
              f"{stats['merges']} merges → **{len(steps)} steps** to explore below.")

    return (
        steps, busiest_first,
        gr.update(value=0, maximum=len(steps) - 1, interactive=True),
        render_step(steps[0], 0, len(steps), busiest_first),
        status, table, recommendation,
    )


def show_step(index, steps, busiest_first):
    """Draw the step the slider points to."""
    if not steps:
        return placeholder_html()
    index = int(index)
    if index < 0:
        index = 0
    if index > len(steps) - 1:
        index = len(steps) - 1
    return render_step(steps[index], index, len(steps), busiest_first)


def step_by(delta):
    """Factory for the Prev / Next buttons."""
    def move(index, steps):
        if not steps:
            return 0
        new_index = int(index) + delta
        if new_index < 0:
            new_index = 0
        if new_index > len(steps) - 1:
            new_index = len(steps) - 1
        return new_index
    return move


def toggle_play(playing):
    """Start or stop auto-play."""
    playing = not playing
    label = "Pause" if playing else "Play"
    return playing, gr.update(value=label), gr.Timer(active=playing)


def auto_advance(index, steps, playing):
    """Called by the timer: move one step forward, stop at the end."""
    if not steps or not playing:
        return index, playing, gr.update(), gr.Timer(active=False)
    if int(index) >= len(steps) - 1:
        return index, False, gr.update(value="Play"), gr.Timer(active=False)
    return int(index) + 1, True, gr.update(), gr.Timer(active=True)


# ---------------------------------------------------------------------------
# Interface layout
# ---------------------------------------------------------------------------
with gr.Blocks(title="Shuttle Stop Merge Sort") as demo:
    steps_state = gr.State([])
    order_state = gr.State(True)
    playing_state = gr.State(False)

    gr.Markdown(INSTRUCTIONS)

    with gr.Row():
        with gr.Column(scale=1):
            stops_box = gr.Textbox(
                label="Shuttle stops (one per line:  Stop name, crowd_count)",
                value=EXAMPLE_TEXT, lines=10,
            )
            with gr.Row():
                n_slider = gr.Slider(2, MAX_STOPS, value=8, step=1, label="How many random stops?")
                random_btn = gr.Button("Random stops")
            order_radio = gr.Radio(
                ["Busiest first", "Quietest first"], value="Busiest first",
                label="Ranking order",
            )
            sort_btn = gr.Button("Sort & visualize", variant="primary")
            status_md = gr.Markdown()

        with gr.Column(scale=2):
            visual_html = gr.HTML(placeholder_html())
            step_slider = gr.Slider(0, 1, value=0, step=1, label="Step", interactive=False)
            with gr.Row():
                first_btn = gr.Button("First")
                prev_btn = gr.Button("Prev")
                play_btn = gr.Button("Play")
                next_btn = gr.Button("Next")
                last_btn = gr.Button("Last")
            recommendation_md = gr.Markdown()
            result_table = gr.Dataframe(
                headers=["Rank", "Stop", "People waiting"],
                label="Final ranking", interactive=False,
            )

    with gr.Accordion("How Merge Sort works here", open=False):
        gr.Markdown(
            "- **Split:** the list is cut in half again and again until every piece has one stop "
            "(a single stop is already sorted).\n"
            "- **Merge:** two sorted pieces are combined by repeatedly comparing only their "
            "*front* stops and moving the winner into the next empty slot.\n"
            "- **Ties:** when two stops have the same crowd, the one from the left piece goes "
            "first, so stops keep the order you typed them (Merge Sort is *stable*).\n"
            "- **Cost:** about n log2(n) comparisons every time, even for already-sorted input."
        )

    timer = gr.Timer(0.9, active=False)

    # --- wiring ---
    random_btn.click(make_random, inputs=n_slider, outputs=stops_box)
    sort_btn.click(
        run_sort, inputs=[stops_box, order_radio],
        outputs=[steps_state, order_state, step_slider, visual_html,
                 status_md, result_table, recommendation_md],
    )
    step_slider.change(show_step, inputs=[step_slider, steps_state, order_state], outputs=visual_html)
    prev_btn.click(step_by(-1), inputs=[step_slider, steps_state], outputs=step_slider)
    next_btn.click(step_by(+1), inputs=[step_slider, steps_state], outputs=step_slider)
    first_btn.click(step_by(-10_000), inputs=[step_slider, steps_state], outputs=step_slider)
    last_btn.click(step_by(+10_000), inputs=[step_slider, steps_state], outputs=step_slider)
    play_btn.click(toggle_play, inputs=playing_state, outputs=[playing_state, play_btn, timer])
    timer.tick(auto_advance, inputs=[step_slider, steps_state, playing_state],
               outputs=[step_slider, playing_state, play_btn, timer])


if __name__ == "__main__":
    # Render (and most hosts) tell the app which port to use through $PORT.
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
