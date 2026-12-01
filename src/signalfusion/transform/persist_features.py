"""Step 15: checksum-verified typed CSV checkpoint -> validated Gold Parquet."""
import json
from pathlib import Path

from pyspark.sql import functions as F, types as T

from signalfusion.io import sha256, write_json


def read_csv_checkpoint(spark, path, schema=None):
    """Read Python csv.writer/RFC4180 quoting, including embedded title newlines."""
    reader = (spark.read.option('header', True).option('mode', 'FAILFAST')
              .option('escape', '"').option('multiLine', True))
    if schema is not None:
        reader = reader.schema(schema)
    return reader.csv(str(path))


def write_verified_parquet(frame, path):
    path = Path(path)
    frame.write.mode('error').option('compression', 'snappy').parquet(str(path))
    restored = frame.sparkSession.read.parquet(str(path))
    original_types = [(f.name, f.dataType) for f in frame.schema.fields]
    if original_types != [(f.name, f.dataType) for f in restored.schema.fields]:
        raise ValueError('Parquet changed column types or order')
    if frame.exceptAll(restored).limit(1).count() or restored.exceptAll(frame).limit(1).count():
        raise ValueError('Parquet round trip changed rows')
    return {'path': str(path), 'rows': restored.count(), 'round_trip_verified': True,
            'schema': restored.schema.jsonValue(), 'partitioning': 'unpartitioned baseline',
            'files': {str(p.relative_to(path)): {'sha256': sha256(p), 'bytes': p.stat().st_size}
                      for p in sorted(path.rglob('*.parquet'))}}


def persist_features(spark, integration_directory, output_path, report_path):
    integration_directory = Path(integration_directory)
    checkpoint = integration_directory/'technology_monthly_features.csv'
    manifest = json.loads((integration_directory/'run.json').read_text())
    if sha256(checkpoint) != manifest['output_sha256']:
        raise ValueError('Step 14 checkpoint checksum mismatch')
    schema = T.StructType.fromJson(manifest['schema'])
    features = read_csv_checkpoint(spark, checkpoint, schema).cache()
    if features.count() != manifest['rows']:
        raise ValueError('Step 14 row count changed')
    nulls = features.agg(*[F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c)
                          for c in features.columns]).first().asDict()
    if nulls != manifest['null_counts']:
        raise ValueError('Typed CSV parsing changed missing-value counts')
    report = write_verified_parquet(features, output_path)
    report.update(step=15, source_csv_sha256=sha256(checkpoint), integration_manifest_sha256=sha256(integration_directory/'run.json'))
    write_json(report_path, report)
    return features, report
