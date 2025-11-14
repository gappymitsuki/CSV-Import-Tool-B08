"""
CSV Reader Utilities
CSV読み込みユーティリティ

Provides utilities for reading partner-provided CSV files with flexible encoding support.
パートナー提供のCSVファイルを柔軟なエンコーディングサポートで読み込むためのユーティリティを提供します。
"""

import csv
from pathlib import Path
from typing import Dict, Generator, Optional


class CSVReader:
    """
    CSV file reader with UTF-8 encoding support
    UTF-8エンコーディングをサポートするCSVファイルリーダー
    """

    def __init__(self, csv_path: Path, max_rows: Optional[int] = None):
        """
        Initialize CSV reader
        CSVリーダーを初期化

        Args:
            csv_path: Path to CSV file
            max_rows: Maximum number of rows to read (None = all rows)
        """
        self.csv_path = csv_path
        self.max_rows = max_rows
        self.headers: list[str] = []

        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")

    def read_rows(self) -> Generator[Dict[str, str], None, None]:
        """
        Read CSV rows as dictionaries
        CSVの行を辞書として読み込む

        Yields:
            Dictionary mapping column name to cell value
            カラム名からセル値へのマッピング辞書

        Example:
            >>> reader = CSVReader(Path("activities.csv"))
            >>> for row in reader.read_rows():
            ...     print(row["Title"])
        """
        with open(self.csv_path, "r", encoding="utf-8") as f:
            # Use csv.DictReader for automatic header handling
            # 自動ヘッダー処理のためにcsv.DictReaderを使用
            reader = csv.DictReader(f)

            # Store headers for reference
            # 参照用にヘッダーを保存
            if reader.fieldnames:
                self.headers = list(reader.fieldnames)

            # Yield rows up to max_rows limit
            # max_rows制限までの行を返す
            for idx, row in enumerate(reader):
                if self.max_rows is not None and idx >= self.max_rows:
                    break

                # Convert None values to empty strings for consistency
                # 一貫性のためにNone値を空文字列に変換
                cleaned_row = {k: (v if v is not None else "") for k, v in row.items()}
                yield cleaned_row

    def get_headers(self) -> list[str]:
        """
        Get CSV headers
        CSVヘッダーを取得

        Returns:
            List of column names
        """
        # If headers not yet loaded, peek at the file
        # ヘッダーがまだロードされていない場合、ファイルを覗く
        if not self.headers:
            with open(self.csv_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                if reader.fieldnames:
                    self.headers = list(reader.fieldnames)

        return self.headers

    def count_rows(self) -> int:
        """
        Count total rows in CSV (excluding header)
        CSV内の総行数をカウント（ヘッダーを除く）

        Returns:
            Number of data rows
        """
        with open(self.csv_path, "r", encoding="utf-8") as f:
            # Skip header row
            # ヘッダー行をスキップ
            reader = csv.reader(f)
            next(reader, None)
            return sum(1 for _ in reader)


def safe_convert_int(value: str) -> Optional[int]:
    """
    Safely convert string to integer
    文字列を安全に整数に変換

    Args:
        value: String value from CSV

    Returns:
        Integer value or None if conversion fails
    """
    if not value or not value.strip():
        return None

    try:
        # Remove commas for numbers like "1,000"
        # "1,000"のような数値のカンマを除去
        cleaned = value.strip().replace(",", "")
        return int(float(cleaned))  # Handle "123.0" style integers
    except (ValueError, TypeError):
        return None


def safe_convert_float(value: str) -> Optional[float]:
    """
    Safely convert string to float
    文字列を安全に浮動小数点数に変換

    Args:
        value: String value from CSV

    Returns:
        Float value or None if conversion fails
    """
    if not value or not value.strip():
        return None

    try:
        # Remove commas for numbers like "1,000.50"
        # "1,000.50"のような数値のカンマを除去
        cleaned = value.strip().replace(",", "")
        return float(cleaned)
    except (ValueError, TypeError):
        return None


def safe_convert_bool(value: str) -> bool:
    """
    Safely convert string to boolean
    文字列を安全にブール値に変換

    Args:
        value: String value from CSV

    Returns:
        Boolean value (defaults to False if unclear)
    """
    if not value:
        return False

    if isinstance(value, bool):
        return value

    value_lower = str(value).lower().strip()
    return value_lower in ("yes", "true", "1", "y", "active", "enabled")
