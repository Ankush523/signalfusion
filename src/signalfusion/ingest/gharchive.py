"""Resumable hourly GH Archive acquisition with checksummed coverage manifests."""
import gzip
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from signalfusion.io import sha256, write_json


def expected_hours(start, end):
    current = datetime.fromisoformat(start)
    last = datetime.fromisoformat(end)
    current = current.replace(tzinfo=timezone.utc) if current.tzinfo is None else current.astimezone(timezone.utc)
    last = last.replace(tzinfo=timezone.utc) if last.tzinfo is None else last.astimezone(timezone.utc)
    if current.minute or current.second or current.microsecond or last.minute or last.second or last.microsecond or current >= last:
        raise ValueError("Use hour-aligned start < exclusive end")
    while current < last:
        yield current
        current += timedelta(hours=1)


def hour_name(hour):
    return f"{hour:%Y-%m-%d}-{hour.hour}.json.gz"


def download(config, start, end):
    hours = list(expected_hours(start, end))
    directory = config["paths"]["archive_raw"]
    directory.mkdir(parents=True, exist_ok=True)
    manifest_path = directory / f"coverage-{hours[0]:%Y%m%d%H}-{hours[-1]:%Y%m%d%H}.json"
    entries = []
    for hour in hours:
        target = directory / hour_name(hour)
        url = "https://data.gharchive.org/" + target.name
        entry = {"hour": hour.isoformat(), "url": url, "path": str(target.resolve())}
        try:
            if not target.exists():
                part = target.with_suffix(target.suffix + ".part")
                with requests.get(url, stream=True, timeout=(30, 180)) as response:
                    response.raise_for_status()
                    with part.open("wb") as stream:
                        for block in response.iter_content(1024 * 1024):
                            stream.write(block)
                # Reading to EOF verifies gzip CRC/truncation before accepting the hour.
                with gzip.open(part, "rb") as stream:
                    for _ in stream:
                        pass
                part.replace(target)
            else:
                with gzip.open(target, "rb") as stream:
                    for _ in stream:
                        pass
            entry.update(status="complete", sha256=sha256(target), bytes=target.stat().st_size)
        except (requests.RequestException, OSError, EOFError) as exc:
            entry.update(status="failed", error=str(exc))
        entries.append(entry)
        write_json(manifest_path, {"start": start, "end_exclusive": end, "hours": entries})
    if any(e["status"] != "complete" for e in entries):
        raise RuntimeError(f"Incomplete archive acquisition; see {manifest_path}")
    return manifest_path


def validate_coverage(manifest_paths, start, end):
    import json
    expected = {h.isoformat() for h in expected_hours(start, end)}
    found = {}
    for manifest in manifest_paths:
        for entry in json.loads(Path(manifest).read_text())["hours"]:
            if entry["hour"] not in expected:
                continue
            if entry["status"] != "complete":
                raise ValueError(f"Failed hour: {entry['hour']}")
            file = Path(entry["path"])
            hour = datetime.fromisoformat(entry["hour"])
            if file.name != hour_name(hour):
                raise ValueError(f"Archive filename does not match its coverage hour: {file}")
            if not file.is_file() or sha256(file) != entry["sha256"]:
                raise ValueError(f"Missing or changed archive: {file}")
            if entry["hour"] in found and found[entry["hour"]] != str(file.resolve()):
                raise ValueError("Conflicting archive files for the same hour")
            found[entry["hour"]] = str(file.resolve())
    missing = expected - found.keys()
    if missing:
        raise ValueError(f"Missing {len(missing)} hourly archives; refusing to label absent data as zero")
    return [found[key] for key in sorted(expected)]
