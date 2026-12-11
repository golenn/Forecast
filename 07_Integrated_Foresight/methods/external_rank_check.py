"""Recalculate the external trend-rank table from the published coordinates."""
import csv
import random
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
SCHEMES = ((40, 25, 20, 15), (55, 20, 15, 10), (30, 45, 15, 10), (30, 15, 40, 15))


def main():
    rows = list(csv.DictReader((OUT / "external_extract.csv").open()))
    source = {r["external_id"]: r for r in rows}

    def split_row(n):
        return [s.strip().replace("*", "") for s in source[f"EXT-02-{n:03}"]["text"].strip("|").split("|")]

    coordinates = {}
    for line in range(33, 45):
        row = split_row(line)
        coordinates[row[0]] = [Decimal(row[i].replace(",", ".")) for i in (4, 6, 8, 5)]
    reported = {}
    for line in range(54, 66):
        row = split_row(line)
        reported[row[0]] = [*row[1:5], row[5].replace(",", ".").rstrip("%")]

    scores = [{key: sum(v * w for v, w in zip(point, scheme)) / 100
               for key, point in coordinates.items()} for scheme in SCHEMES]
    ranks = [{key: 1 + sum(other > value for other in score.values())
              for key, value in score.items()} for score in scores]

    rng = random.Random(2040)
    hits = Counter()
    for _ in range(2000):
        trial = {}
        for key, point in coordinates.items():
            perturbed = [min(10, max(1, float(v) + rng.uniform(-1, 1))) for v in point]
            trial[key] = sum(v * w for v, w in zip(perturbed, SCHEMES[0])) / 100
        hits.update(sorted(trial, key=trial.get, reverse=True)[:7])
    assert sum(hits.values()) == 14000

    with (OUT / "external_rank_check.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["external_trend", "scheme", "recalculated_score", "recalculated_rank",
                         "external_score", "external_rank", "external_mc_percent",
                         "fixed_base_mc_percent", "score_same_2dp", "rank_same"])
        for scheme_idx, score in enumerate(scores):
            for key in sorted(score, key=lambda x: -score[x]):
                orig = reported[key][scheme_idx].replace(",", ".")
                original_score, original_rank = re.fullmatch(r"([0-9.]+) \(#(\d+)\)", orig).groups()
                rank = ranks[scheme_idx][key]
                writer.writerow([key, scheme_idx + 1, str(score[key]), rank,
                                 original_score, original_rank, reported[key][4],
                                 f"{hits[key] / 20:.2f}", abs(score[key] - Decimal(original_score)) <= Decimal("0.005"),
                                 rank == int(original_rank)])


if __name__ == "__main__":
    main()
