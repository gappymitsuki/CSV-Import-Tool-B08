"""
CSV to GappyActivity Mapper
CSVからGappyActivityへのマッパー

Core mapping logic that transforms CSV rows into validated GappyActivity objects.
CSVの行を検証済みのGappyActivityオブジェクトに変換するコアマッピングロジック。
"""

from typing import Dict, Optional, Any
from pydantic import ValidationError

from .models import GappyActivity
from .config import MappingConfig, FieldTransform
from .csv_reader import safe_convert_int, safe_convert_float, safe_convert_bool


class MappingError(Exception):
    """
    Raised when a CSV row cannot be mapped to a GappyActivity
    CSVの行をGappyActivityにマッピングできない場合に発生
    """

    pass


class ActivityMapper:
    """
    Maps CSV rows to GappyActivity objects using a mapping configuration
    マッピング設定を使用してCSVの行をGappyActivityオブジェクトにマッピング
    """

    def __init__(self, mapping_config: MappingConfig, partner_id: str):
        """
        Initialize mapper
        マッパーを初期化

        Args:
            mapping_config: Mapping configuration defining column mappings
            partner_id: Partner ID to assign to all activities
        """
        self.config = mapping_config
        self.partner_id = partner_id

    def map_row(self, row: Dict[str, str], row_index: int) -> GappyActivity:
        """
        Map a single CSV row to GappyActivity
        1つのCSV行をGappyActivityにマッピング

        Args:
            row: Dictionary of CSV column name -> cell value
            row_index: Row number (for error reporting)

        Returns:
            Validated GappyActivity object

        Raises:
            MappingError: If mapping fails (missing required fields, validation errors)
        """
        # Build activity data dictionary
        # アクティビティデータ辞書を構築
        activity_data: Dict[str, Any] = {}

        # Always set partner_id (from CLI parameter, not CSV)
        # partner_idを常に設定（CSVではなくCLIパラメータから）
        activity_data["partner_id"] = self.partner_id

        # Map each field from CSV to GappyActivity
        # 各フィールドをCSVからGappyActivityにマッピング
        for gappy_field, csv_column in self.config.column_mapping.items():
            # Get raw value from CSV row
            # CSVの行から生の値を取得
            raw_value = row.get(csv_column, "").strip() if row.get(csv_column) else ""

            # Apply transformation if configured
            # 設定されている場合は変換を適用
            transform = self.config.get_transform(gappy_field)
            if transform:
                try:
                    value = FieldTransform.apply(transform.type, raw_value)
                except Exception as e:
                    raise MappingError(
                        f"Row {row_index}: Failed to transform field '{gappy_field}' "
                        f"using '{transform.type}': {e}"
                    )
            else:
                # No transformation, use raw value or apply type conversion
                # 変換なし、生の値を使用するか型変換を適用
                value = self._convert_value(gappy_field, raw_value)

            # Use default value if CSV value is empty
            # CSV値が空の場合はデフォルト値を使用
            if value is None or value == "" or (isinstance(value, list) and not value):
                default = self.config.get_default(gappy_field)
                if default is not None:
                    value = default

            # Only set non-empty values (let Pydantic handle defaults)
            # 空でない値のみを設定（Pydanticにデフォルトを処理させる）
            if value is not None and value != "":
                activity_data[gappy_field] = value

        # Validate required fields
        # 必須フィールドを検証
        if "title" not in activity_data or not activity_data["title"]:
            raise MappingError(
                f"Row {row_index}: Missing required field 'title'. "
                "必須フィールド'title'が不足しています。"
            )

        # Create and validate GappyActivity object
        # GappyActivityオブジェクトを作成して検証
        try:
            activity = GappyActivity(**activity_data)
            return activity
        except ValidationError as e:
            # Format validation errors clearly
            # 検証エラーを明確にフォーマット
            errors = []
            for error in e.errors():
                field = ".".join(str(x) for x in error["loc"])
                msg = error["msg"]
                errors.append(f"{field}: {msg}")

            raise MappingError(
                f"Row {row_index}: Validation failed - {'; '.join(errors)}"
            )

    def _convert_value(self, field_name: str, raw_value: str) -> Any:
        """
        Convert raw CSV string value to appropriate Python type based on field name
        フィールド名に基づいて生のCSV文字列値を適切なPython型に変換

        Args:
            field_name: Name of the GappyActivity field
            raw_value: Raw string value from CSV

        Returns:
            Converted value with appropriate type
        """
        if not raw_value or not raw_value.strip():
            return None

        # Integer fields / 整数フィールド
        if field_name in ("duration_minutes",):
            return safe_convert_int(raw_value)

        # Float fields / 浮動小数点フィールド
        if field_name in ("lat", "lng", "price_from", "price_to"):
            return safe_convert_float(raw_value)

        # Boolean fields (if not using transform) / ブール値フィールド（変換を使用しない場合）
        if field_name == "is_active":
            return safe_convert_bool(raw_value)

        # List fields (if not using transform) / リストフィールド（変換を使用しない場合）
        if field_name == "tags":
            # Split comma-separated values
            # カンマ区切りの値を分割
            return [item.strip() for item in raw_value.split(",") if item.strip()]

        # Default: return as string / デフォルト: 文字列として返す
        return raw_value.strip()


def map_csv_to_activities(
    rows: list[Dict[str, str]],
    mapping_config: MappingConfig,
    partner_id: str,
) -> tuple[list[GappyActivity], list[Dict[str, Any]]]:
    """
    Map multiple CSV rows to GappyActivity objects
    複数のCSV行をGappyActivityオブジェクトにマッピング

    Args:
        rows: List of CSV row dictionaries
        mapping_config: Mapping configuration
        partner_id: Partner ID to assign to activities

    Returns:
        Tuple of (successful_activities, errors)
        - successful_activities: List of valid GappyActivity objects
        - errors: List of error dicts with 'row_index', 'row_data', 'error' keys
    """
    mapper = ActivityMapper(mapping_config, partner_id)
    activities = []
    errors = []

    for idx, row in enumerate(rows, start=1):
        try:
            activity = mapper.map_row(row, idx)
            activities.append(activity)
        except MappingError as e:
            # Collect error information for reporting
            # レポート用にエラー情報を収集
            errors.append(
                {
                    "row_index": idx,
                    "row_data": row,
                    "error": str(e),
                }
            )
        except Exception as e:
            # Catch unexpected errors
            # 予期しないエラーをキャッチ
            errors.append(
                {
                    "row_index": idx,
                    "row_data": row,
                    "error": f"Unexpected error: {e}",
                }
            )

    return activities, errors
