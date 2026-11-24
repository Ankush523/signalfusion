"""Resumable bounded OpenAlex acquisition with publication-level provenance."""
import calendar
import gzip
import json
import math
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timezone
from pathlib import Path

import requests

from signalfusion.config import months
from signalfusion.io import read_csv, sha256, write_csv, write_json

SELECT = "id,doi,display_name,publication_date,type,primary_topic,authorships,abstract_inverted_index,is_authors_truncated"


class Client:
    def __init__(self, interval=0.25):
        self.interval = interval
        self.lock = threading.Lock()
        self.last = 0.0
        self.local = threading.local()

    def get(self, path, params):
        if not hasattr(self.local, "session"):
            self.local.session = requests.Session()
            self.local.session.headers.update({"User-Agent": "SignalFusion-research"})
            if os.environ.get("OPENALEX_API_KEY"):
                self.local.session.headers["Authorization"] = "Bearer " + os.environ["OPENALEX_API_KEY"]
        for attempt in range(4):
            with self.lock:
                delay = self.interval - (time.monotonic() - self.last)
                if delay > 0:
                    time.sleep(delay)
                self.last = time.monotonic()
            response = self.local.session.get("https://api.openalex.org/" + path, params=params, timeout=(20, 90))
            if response.status_code in (401, 403):
                raise RuntimeError("OpenAlex requires an activated API key for this operation; set OPENALEX_API_KEY locally.")
            if response.status_code == 429:
                remaining = response.headers.get("X-RateLimit-Remaining")
                if remaining == "0" or any(s in response.text.lower() for s in ("daily", "budget", "credits")):
                    raise RuntimeError("OpenAlex daily allowance exhausted. Resume with an activated OPENALEX_API_KEY or after the provider reset.")
            if response.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            if not response.ok:
                raise RuntimeError(f"OpenAlex HTTP {response.status_code}: {response.text[:600]}")
            return response.json(), {key: value for key, value in response.headers.items() if key.lower().startswith("x-ratelimit")}
        raise RuntimeError("OpenAlex request failed after retries")


def read_page(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return json.load(stream)


def save_page(path, params, data, headers):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(path.suffix + ".part")
    with gzip.open(part, "wt", encoding="utf-8") as stream:
        json.dump({"params": params, "observed_at": datetime.now(timezone.utc).isoformat(),
                   "rate_limit_headers": headers, "response": data}, stream, ensure_ascii=False)
    part.replace(path)


def fetch_partition(client, config, tech, month, directory, end_date=None):
    start = date.fromisoformat(month)
    end = end_date or start.replace(day=calendar.monthrange(start.year, start.month)[1]).isoformat()
    topic = tech["topic_id"]
    if not re.fullmatch(r"T\d+", topic):
        raise ValueError("Invalid OpenAlex topic ID")
    filters = f"primary_topic.id:{topic},from_publication_date:{month},to_publication_date:{end},type:" + "|".join(config["openalex"]["types"])
    directory = Path(directory) / tech["technology_id"] / (f'period-{month}-{end}' if end_date else month[:7])
    directory.mkdir(parents=True, exist_ok=True)
    size = int(config["openalex"]["page_size"])
    total, ids, files = None, set(), []
    page = 1
    while True:
        file = directory / f"page-{page:04}.json.gz"
        params = {"filter": filters, "select": SELECT, "sort": "publication_date:asc", "per_page": size, "page": page}
        if file.exists():
            snapshot = read_page(file)
            saved = snapshot["params"]
            if any(saved.get(k) != params[k] for k in ("filter", "select", "sort", "page")):
                raise ValueError("Cached OpenAlex partition parameters changed; use a new run")
            size = int(saved["per_page"])
            data = snapshot["response"]
        else:
            try:
                data, headers = client.get("works", params)
            except RuntimeError as exc:
                if page == 1 and "HTTP 400" in str(exc) and "per_page" in str(exc):
                    size = int(config["openalex"]["fallback_page_size"])
                    params["per_page"] = size
                    data, headers = client.get("works", params)
                else:
                    raise
            save_page(file, params, data, headers)
        if int(data["meta"]["per_page"]) != size:
            raise ValueError("OpenAlex response page size differs from requested size")
        count = int(data["meta"]["count"])
        if count > 10000:
            raise ValueError("Monthly partition exceeds documented basic pagination depth; use a key/cursor implementation")
        if total is not None and total != count:
            raise ValueError("OpenAlex count changed during partition acquisition; refresh this partition")
        total = count
        expected_length = min(size, max(0, total - (page - 1) * size))
        if len(data["results"]) != expected_length:
            raise ValueError("OpenAlex returned an incomplete page")
        for work in data["results"]:
            if not re.fullmatch(r"https://openalex.org/W\d+", work.get("id", "")):
                raise ValueError("Missing/invalid publication ID")
            if work["id"] in ids:
                raise ValueError("Duplicate work ID across OpenAlex pages; partition is not complete")
            if (work.get("primary_topic") or {}).get("id", "").split("/")[-1] != topic:
                raise ValueError("API returned a work outside the requested primary topic")
            if not month <= work.get("publication_date", "") <= end or work.get("type") not in config["openalex"]["types"]:
                raise ValueError("API returned an out-of-scope publication")
            ids.add(work["id"])
        files.append({"path": str(file.resolve()), "sha256": sha256(file), "rows": len(data["results"])})
        if page >= max(1, math.ceil(total / size)):
            break
        page += 1
    if len(ids) != total:
        raise ValueError("Unique publication count does not match the API total")
    return {"technology_id": tech["technology_id"], "topic_id": topic, "month": month,
            "status": "complete", "publication_count": total, "page_size": size, "pages": files}


def fetch_research_periods(config,run_name,reuse_acquisition=None):
    """Use complete small topic-periods to avoid 24 near-empty API requests.

    Month partitions refer to original period pages with an explicit local
    publication-month filter. Derived month counts are never labeled API counts.
    """
    directory=config['paths']['raw']/run_name;directory.mkdir(parents=True,exist_ok=True)
    technologies=read_csv(config['technology_map']);month_list=list(months(config['start_month'],config['end_month']))
    last=date.fromisoformat(month_list[-1]);end=last.replace(day=calendar.monthrange(last.year,last.month)[1]).isoformat()
    reusable={}
    if reuse_acquisition:
        old=json.loads(Path(reuse_acquisition).read_text())
        for p in old['complete_partitions']:reusable[(p['technology_id'],p['topic_id'],p['month'])]=p
    client=Client(float(config['openalex']['min_request_interval_seconds']));partitions=[]
    for tech in technologies:
        saved=[reusable.get((tech['technology_id'],tech['topic_id'],m)) for m in month_list]
        if all(saved):
            partitions.extend(saved)
        else:
            period=fetch_partition(client,config,tech,month_list[0],directory,end_date=end)
            by_month={m:0 for m in month_list}
            for page in period['pages']:
                for work in read_page(page['path'])['response']['results']:
                    by_month[work['publication_date'][:7]+'-01']+=1
            if sum(by_month.values())!=period['publication_count']:raise ValueError('Period/month reconciliation failed')
            for month in month_list:
                partitions.append({**period,'month':month,'publication_count':by_month[month],
                    'record_month_filter':month,'source_count_basis':'derived by publication_date from complete topic-period pages',
                    'original_period_api_count':period['publication_count']})
        print(f"Acquired complete topic: {tech['technology_id']} {tech['canonical_name']}",flush=True)
        write_json(directory/'acquisition.json',{'start_month':month_list[0],'end_month':month_list[-1],
            'technology_map_sha256':sha256(config['technology_map']),'expected_partitions':len(technologies)*24,
            'complete_partitions':partitions,'failures':[]})
    return directory


def fetch_research(config, run_name):
    if Path(run_name).name != run_name:
        raise ValueError("run_name must be a directory name")
    directory = config["paths"]["raw"] / run_name
    directory.mkdir(parents=True, exist_ok=True)
    technologies = read_csv(config["technology_map"])
    if len({t["technology_id"] for t in technologies}) != len(technologies):
        raise ValueError("Duplicate technology IDs in research topic mapping")
    client = Client(float(config["openalex"]["min_request_interval_seconds"]))
    partitions, failures = [], []
    jobs = [(tech, month) for tech in technologies for month in months(config["start_month"], config["end_month"])]
    with ThreadPoolExecutor(max_workers=int(config["openalex"]["workers"])) as pool:
        futures = {pool.submit(fetch_partition, client, config, tech, month, directory): (tech, month) for tech, month in jobs}
        for future in as_completed(futures):
            tech, month = futures[future]
            try:
                partitions.append(future.result())
                print(f"OpenAlex: {len(partitions)}/{len(jobs)} partitions complete ({tech['technology_id']} {month})", flush=True)
            except Exception as exc:
                failures.append({"technology_id": tech["technology_id"], "month": month, "error": str(exc)})
                print(f"OpenAlex partition failed: {tech['technology_id']} {month}: {exc}", flush=True)
            write_json(directory / "acquisition.json", {"start_month": config["start_month"], "end_month": config["end_month"],
                "technology_map_sha256": sha256(config["technology_map"]),
                "expected_partitions": len(jobs), "complete_partitions": sorted(partitions, key=lambda r: (r["technology_id"], r["month"])),
                "failures": failures})
    if failures:
        raise RuntimeError(f"{len(failures)} OpenAlex partitions failed; successful pages are preserved for resume")
    return directory
