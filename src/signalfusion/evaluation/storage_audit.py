"""Verify source CSV/Parquet multisets independently of report generation."""
import argparse
from pathlib import Path
import yaml
from pyspark.sql import functions as F
from signalfusion.spark import session
from signalfusion.io import sha256,write_json


def run(config_path):
    config_path=Path(config_path).resolve();root=config_path.parent.parent;c=yaml.safe_load(config_path.read_text());spark=session(c);spark.sparkContext.setLogLevel('ERROR');reports={}
    try:
        for name,spec in c['sources'].items():
            csv=root/spec['csv'];parquet=root/spec['parquet'];frame=spark.read.parquet(str(parquet))
            raw=spark.read.option('header','true').csv(str(csv))
            if set(raw.columns)!=set(frame.columns):raise ValueError(f'{name}: source columns differ')
            blank_text=set(spec.get('empty_string_columns', []))
            typed=raw.select(*[(F.coalesce(F.col(field.name),F.lit('')) if field.name in blank_text else F.col(field.name))
                               .cast(field.dataType).alias(field.name) for field in frame.schema])
            left=typed.exceptAll(frame).limit(2).collect();right=frame.exceptAll(typed).limit(2).collect()
            if left or right:raise ValueError(f'{name}: CSV/Parquet rows differ: CSV={left}, Parquet={right}')
            reports[name]=dict(status='passed',rows=frame.count(),csv_sha256=sha256(csv),columns=frame.columns,
                blank_optional_text_normalized=sorted(blank_text),parquet=str(parquet),parquet_sha256={str(p.relative_to(parquet)):sha256(p) for p in parquet.rglob('*.parquet')})
    finally:spark.stop()
    write_json(root/c['output'],dict(status='passed',sources=reports));print(root/c['output'])


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default='config/storage_audit.yml');a=p.parse_args();run(a.config)
if __name__=='__main__':main()
