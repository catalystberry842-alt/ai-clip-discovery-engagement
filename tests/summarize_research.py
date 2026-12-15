"""Describe current evidence coverage; not a model of expected views."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_analyzed(name):
    with (ROOT / "research" / f"{name}.csv").open(newline="", encoding="utf-8") as handle:
        return [row for row in csv.DictReader(handle) if row["review_state"] == "analyzed"]


def summarize(rows):
    return {
        "reviewed": len(rows),
        "distinct_posting_accounts": len({r["posting_account"].casefold() for r in rows}),
        "post_views_bands": dict(Counter(r["view_band"] or "unlabeled" for r in rows)),
        "duration_bands": dict(Counter(r["duration_band"] or "unlabeled" for r in rows)),
        "with_original_youtube_locator": sum(bool(r["original_youtube_url"].strip()) for r in rows),
        "with_observed_reactions_notes": sum(bool(r["observed_reactions"].strip()) for r in rows),
        "with_separate_video_plays": sum(bool(r["video_plays"].strip()) for r in rows),
        "original_bounds_status": dict(Counter(r["original_bounds_verified"] or "unrecorded" for r in rows)),
    }


def main():
    hits = read_analyzed("clip-dataset")
    lower = read_analyzed("control-dataset")
    hit_groups = {r["match_id"] for r in hits if r["match_id"].strip()}
    comparable = Counter(r["match_id"] for r in lower if r["match_id"] in hit_groups)
    report = {
        "high_view": summarize(hits),
        "lower_view": summarize(lower),
        "provisional_matched_control_rows": sum(comparable.values()),
        "distinct_match_groups": len(comparable),
        "lower_view_rows_per_match_group": dict(comparable),
        "limit": "Convenience sample. Descriptive counts only; no age or reach adjustment, retention or causal estimates.",
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
