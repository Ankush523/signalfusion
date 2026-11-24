"""Shared local/cluster Spark session configuration."""
import os
import sys


def session(config):
    from pyspark.sql import SparkSession
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    return (SparkSession.builder.appName("SignalFusion-developer")
            .master(config["spark"]["master"])
            .config("spark.sql.session.timeZone", "UTC")
            .config("spark.sql.shuffle.partitions", str(config["spark"]["shuffle_partitions"]))
            .config("spark.ui.enabled", "false")
            .getOrCreate())
