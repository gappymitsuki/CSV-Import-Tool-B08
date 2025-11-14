"""
Gappy CSV Importer
Gappy CSVインポーター

A CLI tool for importing partner-provided activity CSV files into Gappy's platform.
パートナー提供のアクティビティCSVファイルをGappyプラットフォームにインポートするためのCLIツール。
"""

__version__ = "0.1.0"

from .models import GappyActivity
from .config import MappingConfig, load_mapping_config
from .csv_reader import CSVReader
from .mapper import ActivityMapper, map_csv_to_activities
from .importer import GappyImporter, import_activities_in_batches

__all__ = [
    "GappyActivity",
    "MappingConfig",
    "load_mapping_config",
    "CSVReader",
    "ActivityMapper",
    "map_csv_to_activities",
    "GappyImporter",
    "import_activities_in_batches",
]
