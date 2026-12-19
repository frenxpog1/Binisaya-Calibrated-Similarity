"""Regenerate the README figure using only the release's aggregate CSV."""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "results"
REFERENCES = (("R1", "R1"), ("R2", "R2"), ("R3", "R3"), ("majority", "At least two"), ("unanimous", "All three"))


def render():
    with (BASE / "december-2026.csv").open(encoding="utf-8", newline="") as stream:
        rows = {(row["reference"], row["method"]): row for row in csv.DictReader(stream)
                if row["cohort"] == "matched"}
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="944" height="388" viewBox="0 0 944 388" role="img" aria-labelledby="title desc">',
        '<title id="title">Change in flagged pairs found at two review limits</title>',
        '<desc id="desc">Cebuano composite minus KD-style on 2,189 matched pairs. Counts at 100 and 500 appear side by side. Overlapping rows should be read separately.</desc>',
        '<rect width="944" height="388" fill="#f7f9fa" rx="10"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#162d3d">',
        '<text x="26" y="38" font-size="23" font-weight="bold">Which flags appear earlier?</text>',
        '<text x="26" y="66" font-size="16" fill="#485d6c">Cebuano composite minus KD-style   ·   2,189 pairs   ·   December 2026</text>',
        '<path d="M26 118H918M26 249H918M26 341H918" stroke="#d3dee4"/>',
        '<g font-size="16" font-weight="bold"><text x="26" y="104">Flagged by</text><text x="215" y="104">First 100 pairs</text><text x="585" y="104">First 500 pairs</text></g>',
    ]
    for x, budget in [(252, 100), (622, 500)]:
        parts.append(f'<path d="M{x} 126v207" stroke="#8499a2" stroke-width="1.2"/>')
        for i, (key, name) in enumerate(REFERENCES):
            y = 143 + 42 * i + 4 * (i >= 3)
            def count(method):
                return int(rows[key, method][f"hits_at_{budget}"])
            diff = count("composite") - count("kd_style")
            assert -7 <= diff <= 40, "Update the figure scale to fit the results"
            if x == 252:
                parts.append(f'<text x="26" y="{y+6}" font-size="17">{name}</text>')
            col = "#006c65" if diff > 0 else "#974520" if diff < 0 else "#4e6271"
            end = x + diff * 6
            if diff:
                parts.append(f'<rect x="{min(x, end)}" y="{y-8}" width="{abs(diff)*6}" height="16" fill="{col}" rx="2"/>')
            else:
                parts.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{col}"/>')
            label = f"{diff:+}" if diff else "0"
            anchor, pos = ("end", end - 10) if diff < 0 else ("start", end + 10)
            parts.append(f'<text x="{pos}" y="{y+6}" text-anchor="{anchor}" font-size="17" font-weight="bold" fill="{col}">{label}</text>')
    parts.append('<text x="26" y="370" fill="#485d6c" font-size="15">Positive counts mean more flags in the same number of checks. The rows overlap.</text></g></svg>')
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    (BASE / "review-limits.svg").write_text(render(), encoding="utf-8")
