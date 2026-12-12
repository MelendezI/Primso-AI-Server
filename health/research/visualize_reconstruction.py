#!/usr/bin/env python3

from pathlib import Path
from html import escape

from run_context_experiment import (
    get_observations,
    find_episodes,
    eligible,
    CEILING
)

from reconstruction_models import reconstruct, evaluate


OUTPUT = Path(
    "/srv/ai-data/research/dark-data/"
    "DD-VIZ-001.html"
)


def make_graph(before, hidden, after, predictions):

    rows = before + hidden + after

    origin = rows[0][0]

    times = [
        (row[0] - origin).total_seconds() / 60
        for row in rows
    ]

    actual = [row[1] for row in rows]

    all_values = (
        actual
        + predictions["hermite_2"]
        + predictions["hermite_3"]
        + [CEILING]
    )

    low = min(all_values) - 15
    high = max(all_values) + 15

    width = 1000
    height = 350

    left = 65
    right = 975
    top = 25
    bottom = 305

    def x(t):
        return left + t / times[-1] * (right-left)

    def y(value):
        return bottom - (
            (value-low) / (high-low)
        ) * (bottom-top)

    def line(ts, values, color, opacity=1,
             dash="", thickness=3):

        points = " ".join(
            f"{x(t):.2f},{y(v):.2f}"
            for t, v in zip(ts, values)
        )

        return (
            f'<polyline points="{points}" '
            f'fill="none" stroke="{color}" '
            f'stroke-width="{thickness}" '
            f'opacity="{opacity}" '
            f'stroke-dasharray="{dash}"/>'
        )

    first = len(before)
    last = first + len(hidden)

    hidden_times = times[first:last]

    masked = actual.copy()

    for index in range(first, last):
        masked[index] = CEILING

    svg = [
        f'<svg viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#10141f"/>'
    ]

    for value in range(
        int(low // 25) * 25,
        int(high) + 1,
        25
    ):

        if not low <= value <= high:
            continue

        yy = y(value)

        svg.append(
            f'<line x1="{left}" y1="{yy}" '
            f'x2="{right}" y2="{yy}" '
            f'stroke="#303747"/>'
        )

        svg.append(
            f'<text x="8" y="{yy+4}" '
            f'fill="#9ca3af" font-size="12">'
            f'{value}</text>'
        )

    svg.append(
        f'<rect x="{x(hidden_times[0])}" '
        f'y="{top}" '
        f'width="{x(hidden_times[-1])-x(hidden_times[0])}" '
        f'height="{bottom-top}" '
        f'fill="#a855f7" opacity="0.07"/>'
    )

    svg.append(line(
        times, actual, "#ffffff", 0.9
    ))

    svg.append(line(
        times, masked, "#f59e0b", 0.85, "5 5"
    ))

    for name, color in (
        ("hermite_2", "#c084fc"),
        ("hermite_3", "#60a5fa")
    ):

        model_times = (
            [times[first-1]]
            + hidden_times
            + [times[last]]
        )

        model_values = (
            [actual[first-1]]
            + predictions[name]
            + [actual[last]]
        )

        svg.append(line(
            model_times,
            model_values,
            color,
            0.75,
            "8 4",
            3
        ))

    for t, value in zip(times, actual):

        svg.append(
            f'<circle cx="{x(t):.2f}" '
            f'cy="{y(value):.2f}" r="2.5" '
            f'fill="#ffffff" opacity="0.8"/>'
        )

    for minute in range(0, int(times[-1])+1, 15):

        svg.append(
            f'<text x="{x(minute)}" y="330" '
            f'fill="#9ca3af" font-size="12" '
            f'text-anchor="middle">{minute}m</text>'
        )

    svg.append("</svg>")

    return "".join(svg)


def main():

    observations = get_observations()
    episodes = find_episodes(observations)

    sections = []

    for start, end in episodes:

        if not eligible(observations, start, end, 3):
            continue

        before = observations[start-3:start]
        hidden = observations[start:end]
        after = observations[end:end+3]

        # Do not expose above-ceiling values to the models.
        if any(
            row[1] > CEILING
            for row in before + after
        ):
            continue

        timestamps = [row[0] for row in hidden]

        predictions = {}

        for window in (2, 3):

            result = reconstruct(
                before[-window:],
                after[:window],
                timestamps,
                CEILING
            )

            predictions[f"hermite_{window}"] = (
                result["cubic_hermite"]
            )

        actual = [row[1] for row in hidden]

        number = len(sections) + 1

        section = [
            '<section>',
            f'<h2>Research case {number}</h2>',
            f'<p>{escape(str(timestamps[0]))}</p>',
            f'<p>Hidden observations: {len(hidden)}</p>',
            f'<p>Recorded peak: {max(actual):.2f} mg/dL</p>'
        ]

        section.append(
            make_graph(
                before, hidden, after, predictions
            )
        )

        section.append(
            '<table><tr><th>Model</th>'
            '<th>Estimated peak</th>'
            '<th>MAE</th><th>Peak error</th></tr>'
        )

        for name, values in predictions.items():

            metrics = evaluate(
                actual, values, timestamps
            )

            section.append(
                f"<tr><td>{name}</td>"
                f"<td>{metrics['predicted_peak']:.2f}</td>"
                f"<td>{metrics['mae']:.2f}</td>"
                f"<td>{metrics['peak_error']:+.2f}</td></tr>"
            )

        section.append("</table></section>")

        sections.append("".join(section))

    if not sections:
        raise RuntimeError("No eligible research cases.")

    html = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Prismo - Dark Data Research</title>
<style>
body {
    background: #090c14;
    color: #e5e7eb;
    font-family: system-ui, sans-serif;
    max-width: 1150px;
    margin: 40px auto;
    padding: 20px;
}
h1 { color: #c084fc; }
h2 { color: #e5e7eb; }
section {
    background: #141925;
    border: 1px solid #303747;
    border-radius: 12px;
    padding: 24px;
    margin: 25px 0;
}
table {
    width: 100%;
    border-collapse: collapse;
}
th, td {
    padding: 10px;
    text-align: left;
    border-bottom: 1px solid #303747;
}
svg { width: 100%; }
.warning {
    background: #382417;
    padding: 18px;
    border-radius: 8px;
}
</style>
</head>
<body>
<h1>PRISMO // DARK DATA ANALYTICS</h1>
<h2>DD-VIZ-001 - Reconstruction Research</h2>
<div class="warning">
Experimental artificial censoring research.
Not validated for clinical or medical use.
Source timezone remains unverified.
</div>
<p>White: recorded observations</p>
<p style="color:#f59e0b">Amber: artificially capped data</p>
<p style="color:#c084fc">Purple: Hermite-2 reconstruction</p>
<p style="color:#60a5fa">Blue: Hermite-3 reconstruction</p>
"""

    html += f"<p>Research cases: {len(sections)}</p>"
    html += "".join(sections)
    html += "</body></html>"

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT.open("w", encoding="utf-8") as file:
        file.write(html)

    OUTPUT.chmod(0o600)

    print("=" * 65)
    print("PRISMO - RECONSTRUCTION VISUALIZATION")
    print("=" * 65)
    print(f"Research cases: {len(sections)}")
    print(f"Report: {OUTPUT}")
    print("Database changes: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
