"""Validated, repository-relative batch configuration."""
from datetime import date
from pathlib import Path

import yaml


def load_config(path):
    path = Path(path).resolve()
    data = yaml.safe_load(path.read_text())
    root = path.parent.parent
    for key in ("start_month", "end_month"):
        value = date.fromisoformat(str(data[key]))
        if value.day != 1:
            raise ValueError(f"{key} must be the first of a month")
        data[key] = value.isoformat()
    if data["start_month"] > data["end_month"]:
        raise ValueError("start_month must not follow end_month")
    today = date.today().replace(day=1).isoformat()
    if data["end_month"] >= today:
        raise ValueError("Only complete historical months are permitted")
    for key in ("dictionary", "repository_reviews"):
        data[key] = root / data[key]
    if data.get('dictionary_lock'):
        data['dictionary_lock']=root/data['dictionary_lock']
    if data.get('matching_rules'):
        data['matching_rules']=root/data['matching_rules']
    data["paths"] = {key: root / value for key, value in data["paths"].items()}
    return data


def months(start, end):
    current = date.fromisoformat(start)
    final = date.fromisoformat(end)
    while current <= final:
        yield current.isoformat()
        current = date(current.year + (current.month == 12), current.month % 12 + 1, 1)


def load_research_config(path):
    path = Path(path).resolve()
    data = yaml.safe_load(path.read_text())
    root = path.parent.parent
    for key in ("start_month", "end_month"):
        value = date.fromisoformat(str(data[key]))
        if value.day != 1:
            raise ValueError(f"{key} must be the first day of a month")
        data[key] = value.isoformat()
    if data["start_month"] > data["end_month"] or data["end_month"] >= date.today().replace(day=1).isoformat():
        raise ValueError("Research window must contain only complete historical months")
    for key in ("technology_map", "aliases", "developer_monthly"):
        data[key] = root / data[key]
    if data.get('dictionary_lock'):
        data['dictionary_lock']=root/data['dictionary_lock']
    if data.get('matching_rules'):
        data['matching_rules']=root/data['matching_rules']
    data["paths"] = {key: root / value for key, value in data["paths"].items()}
    return data
