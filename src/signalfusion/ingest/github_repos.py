"""GitHub search snapshots and separately reviewed stable-ID mappings."""
import json
import math
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from signalfusion.io import read_csv, write_csv, write_json
from signalfusion.matching.github import load_aliases, match_repository, normalize

CANDIDATE_COLUMNS = ["repo_id", "full_name", "html_url", "technology_id", "canonical_name",
                     "matched_alias", "matched_fields", "match_status", "description", "topics",
                     "created_at", "metadata_observed_at", "source_file", "review_status", "review_notes"]
MAP_COLUMNS = ["repo_id", "technology_id", "canonical_name", "full_name", "html_url",
               "matched_alias", "matched_fields", "metadata_observed_at", "source_file",
               "reviewed_by", "reviewed_at", "review_notes"]


def seed_candidates(config, seeds_csv, run_name):
    """Resolve explicitly curated seed repos; persist metadata, never approve."""
    aliases = load_aliases(config["dictionary"])
    if not run_name or Path(run_name).name != run_name:
        raise ValueError("run_name must be a single directory name")
    raw = config["paths"]["github_raw"] / run_name
    output = config["paths"]["outputs"] / run_name
    raw.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    cached = {}
    for path in config["paths"]["github_raw"].glob("*/query-*.json"):
        snapshot = json.loads(path.read_text())
        for repo in snapshot["response"]["items"]:
            cached[repo["full_name"].casefold()] = (repo, snapshot["observed_at"], str(path))
    client = requests.Session()
    client.headers.update({"Accept": "application/vnd.github+json", "User-Agent": "SignalFusion-research"})
    if os.environ.get("GITHUB_TOKEN"):
        client.headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    rows, audit = [], []
    for index, seed in enumerate(read_csv(seeds_csv)):
        name = seed["repository_full_name"]
        file = raw / f"seed-{index:03}.json"
        if file.exists():
            snapshot = json.loads(file.read_text())
            if snapshot["requested_name"] != name:
                raise ValueError("Seed list changed during resume; use a new run name")
            repo, observed, source = snapshot["response"], snapshot["observed_at"], str(file)
        elif name.casefold() in cached:
            repo, observed, source = cached[name.casefold()]
        else:
            response = client.get("https://api.github.com/repos/" + name, timeout=60)
            response.raise_for_status()
            repo = response.json()
            observed, source = datetime.now(timezone.utc).isoformat(), str(file)
            write_json(file, {"requested_name": name, "observed_at": observed, "response": repo})
            time.sleep(1)
        matches = [m for m in match_repository(repo, aliases) if m["technology_id"] == seed["technology_id"]]
        if not matches or repo.get("fork"):
            audit.append({**seed, "reason": "fork" if repo.get("fork") else "no_approved_metadata_alias"})
        for match in matches if not repo.get("fork") else []:
            rows.append({**match, "repo_id": str(repo["id"]), "full_name": repo["full_name"],
                         "html_url": repo["html_url"], "description": repo.get("description") or "",
                         "topics": ";".join(repo.get("topics") or []), "created_at": repo["created_at"],
                         "metadata_observed_at": observed, "source_file": source,
                         "review_status": "pending", "review_notes": seed["review_notes"]})
    write_csv(output / "repository_candidates.csv", rows, CANDIDATE_COLUMNS)
    write_csv(output / "seed_audit.csv", audit, ["technology_id", "repository_full_name", "reason", "review_notes"])
    return output


def discover(config, run_name, proposed=False, resume=False):
    if not run_name or Path(run_name).name != run_name:
        raise ValueError("run_name must be a single directory name")
    aliases = load_aliases(config["dictionary"], proposed=proposed)
    raw = config["paths"]["github_raw"] / run_name
    output = config["paths"]["outputs"] / run_name
    raw.mkdir(parents=True, exist_ok=resume)
    output.mkdir(parents=True, exist_ok=resume)
    session = requests.Session()
    session.headers.update({"Accept": "application/vnd.github+json", "User-Agent": "SignalFusion-research"})
    if os.environ.get("GITHUB_TOKEN"):
        session.headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    stats, repos = [], {}
    per_page = int(config["github"]["per_page"])
    max_pages = int(config["github"]["max_pages"])
    if not 1 <= per_page <= 100 or not 1 <= max_pages <= 10:
        raise ValueError("GitHub search requires 1..100 per_page and 1..10 max_pages")
    phrases = sorted({normalize(a["alias"]) for a in aliases})
    for index, phrase in enumerate(phrases):
        query = f'"{phrase}" in:name,description,topics'
        if not config["github"]["include_forks"]:
            query += " fork:false"
        retrieved, total, incomplete = 0, 0, False
        for page in range(1, max_pages + 1):
            file = raw / f"query-{index:03d}-page-{page:02d}.json"
            if resume and file.exists():
                snapshot = json.loads(file.read_text())
                if snapshot["query"] != query or snapshot["page"] != page:
                    raise ValueError("Cached search parameters differ; use a new run name")
                observed, data = snapshot["observed_at"], snapshot["response"]
            else:
                # Low unauthenticated search limits apply across the full run.
                time.sleep(float(config["github"]["request_interval_seconds"]))
                response = session.get("https://api.github.com/search/repositories",
                                       params={"q": query, "per_page": per_page, "page": page,
                                               "sort": "updated", "order": "desc"}, timeout=60)
                if response.status_code in (403, 429):
                    write_json(output / "failure.json", {"query": query, "status": response.status_code,
                        "retry_after": response.headers.get("Retry-After"),
                        "rate_limit_reset": response.headers.get("X-RateLimit-Reset")})
                response.raise_for_status()
                data = response.json()
                observed = datetime.now(timezone.utc).isoformat()
                write_json(file, {"query": query, "page": page, "observed_at": observed, "response": data})
            total = int(data["total_count"])
            incomplete = incomplete or bool(data.get("incomplete_results"))
            for repo in data["items"]:
                repos.setdefault(str(repo["id"]), (repo, observed, str(file)))
            retrieved += len(data["items"])
            if len(data["items"]) < per_page or page >= math.ceil(min(total, 1000) / per_page):
                break
        stats.append({"query": query, "total_count": total, "retrieved": retrieved,
                      "truncated": retrieved < total, "incomplete_results": incomplete})
        write_json(output / "search_coverage.json", stats)
    candidates, unmatched = [], []
    for repo_id, (repo, observed, file) in sorted(repos.items()):
        matches = match_repository(repo, aliases)
        if not matches:
            unmatched.append({"repo_id": repo_id, "full_name": repo["full_name"], "reason": "no_token_phrase_match", "source_file": file})
        for match in matches:
            candidates.append({**match, "repo_id": repo_id, "full_name": repo["full_name"],
                "html_url": repo["html_url"], "description": repo.get("description") or "",
                "topics": ";".join(repo.get("topics") or []), "created_at": repo["created_at"],
                "metadata_observed_at": observed, "source_file": file,
                "review_status": "pending", "review_notes": ""})
    write_csv(output / "repository_candidates.csv", candidates, CANDIDATE_COLUMNS)
    write_csv(output / "unmatched_repositories.csv", unmatched, ["repo_id", "full_name", "reason", "source_file"])
    write_json(output / "run.json", {"proposed_aliases": proposed, "candidate_rows": len(candidates),
               "unique_repositories": len(repos), "historical_labels": False})
    return output


def build_reviewed_map(config, candidate_file):
    aliases = load_aliases(config["dictionary"])
    approved = {(a["technology_id"], a["alias"]) for a in aliases}
    names = {a["technology_id"]: a["canonical_name"] for a in aliases}
    candidates = read_csv(candidate_file)
    reviews = read_csv(config["repository_reviews"])
    seen, rows, audit = set(), [], []
    grouped = {}
    for c in candidates:
        grouped.setdefault((c["repo_id"], c["technology_id"]), []).append(c)
    for review in reviews:
        key = (review["repo_id"], review["technology_id"])
        if key in seen:
            raise ValueError(f"Duplicate repository review: {key}")
        seen.add(key)
        if review["decision"] not in ("approved", "rejected", "pending"):
            raise ValueError(f"Invalid review decision for {key}")
        if review["decision"] != "approved":
            audit.append({**review, "reason": "not_approved"})
            continue
        if not review["reviewed_by"].strip() or not review["reviewed_at"].strip():
            raise ValueError(f"Approved review needs reviewer and review timestamp: {key}")
        datetime.fromisoformat(review["reviewed_at"].replace("Z", "+00:00"))
        matches = [c for c in grouped.get(key, []) if
                   (c["technology_id"], c["matched_alias"]) in approved and c["match_status"] == "candidate"]
        if not matches:
            raise ValueError(f"No unambiguous candidate with approved alias for {key}")
        row = dict(sorted(matches, key=lambda c: c["matched_alias"])[0])
        if not row["repo_id"].isdigit() or int(row["repo_id"]) <= 0:
            raise ValueError("Repository IDs must be positive integers")
        row.update({"canonical_name": names[row["technology_id"]], **review})
        row["matched_alias"] = ";".join(sorted({c["matched_alias"] for c in matches}))
        rows.append(row)
    for key in grouped.keys() - seen:
        audit.append({"repo_id": key[0], "technology_id": key[1], "reason": "missing_review"})
    if not rows:
        raise ValueError("No approved repository mappings; candidate review is required")
    output = config["paths"]["outputs"] / "reviewed"
    # Write immutable mapping versions; monthly processing receives the exact CSV path.
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = output / stamp
    output.mkdir(parents=True, exist_ok=False)
    write_csv(output / "github_repo_map.csv", sorted(rows, key=lambda r: (r["technology_id"], int(r["repo_id"]))), MAP_COLUMNS)
    write_csv(output / "review_audit.csv", audit, ["repo_id", "technology_id", "decision", "reason"])
    return output
