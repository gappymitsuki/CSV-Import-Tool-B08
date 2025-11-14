"""
Mapping Configuration Models and Loader
マッピング設定のモデルとローダー

Defines the structure of mapping configuration YAML files and provides loading utilities.
マッピング設定YAMLファイルの構造を定義し、ロード用のユーティリティを提供します。
"""

from typing import Dict, Optional, Any, Literal
from pathlib import Path
import yaml
from pydantic import BaseModel, Field, field_validator


class FieldTransform(BaseModel):
    """
    Field transformation configuration
    フィールド変換設定

    Defines how to transform a raw CSV value before mapping to GappyActivity.
    GappyActivityにマッピングする前にCSV値をどのように変換するかを定義します。
    """

    type: Literal["split_comma", "bool_from_str"] = Field(
        ..., description="Type of transformation to apply"
    )

    @classmethod
    def apply(cls, transform_type: str, value: str) -> Any:
        """
        Apply transformation to a value
        値に変換を適用

        Args:
            transform_type: Type of transformation (split_comma, bool_from_str)
            value: Raw value from CSV

        Returns:
            Transformed value
        """
        if not value or (isinstance(value, str) and not value.strip()):
            # Handle empty values / 空の値を処理
            if transform_type == "split_comma":
                return []
            elif transform_type == "bool_from_str":
                return False
            return None

        if transform_type == "split_comma":
            # Split comma-separated string into list / カンマ区切りの文字列をリストに分割
            if isinstance(value, str):
                return [item.strip() for item in value.split(",") if item.strip()]
            return value

        elif transform_type == "bool_from_str":
            # Convert string to boolean / 文字列をブール値に変換
            if isinstance(value, bool):
                return value
            if isinstance(value, str):
                value_lower = value.lower().strip()
                # Accept: yes/no, true/false, 1/0, y/n
                if value_lower in ("yes", "true", "1", "y", "active", "enabled"):
                    return True
                elif value_lower in ("no", "false", "0", "n", "inactive", "disabled"):
                    return False
            return bool(value)

        return value


class MappingConfig(BaseModel):
    """
    Complete mapping configuration
    完全なマッピング設定

    Defines how partner CSV columns map to Gappy activity schema fields.
    パートナーCSVカラムがGappyアクティビティスキーマフィールドにどうマッピングされるかを定義します。
    """

    # Column mapping: GappyActivity field name -> CSV column name
    # カラムマッピング: GappyActivityフィールド名 -> CSVカラム名
    column_mapping: Dict[str, str] = Field(
        ..., description="Map of GappyActivity field names to CSV column names"
    )

    # Default values to use when CSV cell is empty
    # CSVセルが空の場合に使用するデフォルト値
    defaults: Dict[str, Any] = Field(
        default_factory=dict, description="Default values for fields when CSV is empty"
    )

    # Field transformations
    # フィールド変換
    transforms: Dict[str, FieldTransform] = Field(
        default_factory=dict, description="Transformations to apply to specific fields"
    )

    @field_validator('column_mapping')
    @classmethod
    def validate_required_fields(cls, v):
        """
        Ensure required fields are mapped
        必須フィールドがマッピングされていることを確認
        """
        required_fields = {'title', 'partner_id'}
        mapped_fields = set(v.keys())

        # partner_id is typically set via CLI, not CSV mapping
        # partner_idは通常CSVマッピングではなくCLI経由で設定される
        if 'title' not in mapped_fields:
            raise ValueError(
                "Mapping configuration must include 'title' field. "
                "マッピング設定には'title'フィールドが必要です。"
            )

        return v

    def get_csv_column(self, gappy_field: str) -> Optional[str]:
        """
        Get the CSV column name for a Gappy field
        Gappyフィールドに対応するCSVカラム名を取得

        Args:
            gappy_field: Name of the field in GappyActivity schema

        Returns:
            CSV column name or None if not mapped
        """
        return self.column_mapping.get(gappy_field)

    def get_default(self, gappy_field: str) -> Any:
        """
        Get the default value for a field
        フィールドのデフォルト値を取得

        Args:
            gappy_field: Name of the field in GappyActivity schema

        Returns:
            Default value or None if not specified
        """
        return self.defaults.get(gappy_field)

    def get_transform(self, gappy_field: str) -> Optional[FieldTransform]:
        """
        Get the transformation config for a field
        フィールドの変換設定を取得

        Args:
            gappy_field: Name of the field in GappyActivity schema

        Returns:
            FieldTransform object or None if no transformation
        """
        return self.transforms.get(gappy_field)


def load_mapping_config(config_path: Path) -> MappingConfig:
    """
    Load mapping configuration from YAML file
    YAMLファイルからマッピング設定をロード

    Args:
        config_path: Path to YAML configuration file

    Returns:
        MappingConfig object

    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If YAML is invalid or doesn't match schema
    """
    if not config_path.exists():
        raise FileNotFoundError(f"Mapping config file not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        try:
            raw_config = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in config file: {e}")

    if not raw_config:
        raise ValueError("Config file is empty")

    # Convert transforms dict to FieldTransform objects
    # transformsのdictをFieldTransformオブジェクトに変換
    if "transforms" in raw_config and raw_config["transforms"]:
        transforms = {}
        for field_name, transform_config in raw_config["transforms"].items():
            if isinstance(transform_config, dict):
                transforms[field_name] = FieldTransform(**transform_config)
        raw_config["transforms"] = transforms

    try:
        return MappingConfig(**raw_config)
    except Exception as e:
        raise ValueError(f"Invalid mapping configuration: {e}")
