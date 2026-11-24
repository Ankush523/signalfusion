"""Deterministic samples for repository relevance review; never auto-approve."""
import hashlib

from signalfusion.ingest.github_repos import CANDIDATE_COLUMNS
from signalfusion.io import read_csv, write_csv


def review_sample(candidate_csv, output_csv, per_technology=5):
    if per_technology < 1:
        raise ValueError("per_technology must be positive")
    pairs = {}
    for row in read_csv(candidate_csv):
        pairs.setdefault((row["technology_id"], row["repo_id"]), row)
    sampled = []
    for technology in sorted({tech for tech, repo in pairs}):
        group = [row for (tech, repo), row in pairs.items() if tech == technology]
        group.sort(key=lambda row: hashlib.sha256(f"signalfusion-review-v1:{technology}:{row['repo_id']}".encode()).hexdigest())
        for row in group[:per_technology]:
            sampled.append({**row, "decision": "pending", "reviewed_by": "", "reviewed_at": ""})
    write_csv(output_csv, sampled, CANDIDATE_COLUMNS + ["decision", "reviewed_by", "reviewed_at"])
    return len(sampled)
