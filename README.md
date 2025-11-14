# Gappy CSV Importer / Gappy CSVインポーター

**EN**: A CLI tool for importing partner-provided activity CSV files into Gappy's activity platform.

**JP**: 宿泊施設・DMOなどのパートナーが持つアクティビティCSVを、Gappyのアクティビティスキーマにマッピングし、インポートAPI（モック含む）へ送信するためのCLIツールです。

---

## 📋 Overview / 概要

This tool helps **hotels**, **DMOs**, **commercial facilities**, and other partners convert their CSV files containing activity data into Gappy's standardized activity schema and import them into the Gappy platform.

このツールは、**ホテル**、**DMO**、**商業施設**などのパートナーが、アクティビティデータを含むCSVファイルをGappyの標準化されたアクティビティスキーマに変換し、Gappyプラットフォームにインポートするのを支援します。

### Key Features / 主な機能

- ✅ **Flexible CSV mapping** - Map any CSV column structure to Gappy's activity schema using a YAML config file
- ✅ **Validation** - Validates data before sending to API
- ✅ **Dry-run mode** - Preview and validate without actually importing
- ✅ **Batch import** - Efficiently sends activities in configurable batches
- ✅ **Error reporting** - Clear error messages for invalid rows
- ✅ **Extensible** - Easy to add new fields or transformations

---

## 🚀 Quick Start / クイックスタート

### Installation / インストール

1. **Clone the repository / リポジトリをクローン:**

```bash
git clone <repository-url>
cd CSV-Import-Tool-B08
```

2. **Install dependencies / 依存関係をインストール:**

```bash
pip install -e .
```

Or install dependencies directly:

```bash
pip install pydantic httpx pyyaml python-dotenv
```

### Setup / セットアップ

1. **Copy environment template / 環境設定テンプレートをコピー:**

```bash
cp .env.example .env
```

2. **Edit `.env` and set your API key / `.env`を編集してAPIキーを設定:**

```bash
GAPPY_API_KEY=your_actual_api_key_here
GAPPY_BASE_URL=https://api.gappy.jp
```

### Try the dry-run example / ドライラン例を試す

```bash
./examples/run_dry_run.sh
```

Or run directly:

```bash
python -m gappy_import \
  --csv examples/sample_input.csv \
  --mapping examples/sample_mapping.yml \
  --partner-id hotel_shibuya_001 \
  --dry-run
```

---

## 📖 Usage / 使い方

### Basic Commands / 基本コマンド

#### Dry-run (validate without importing) / ドライラン（インポートせずに検証）

```bash
python -m gappy_import \
  --csv YOUR_FILE.csv \
  --mapping YOUR_MAPPING.yml \
  --partner-id YOUR_PARTNER_ID \
  --dry-run
```

#### Import to API / APIにインポート

```bash
python -m gappy_import \
  --csv YOUR_FILE.csv \
  --mapping YOUR_MAPPING.yml \
  --partner-id YOUR_PARTNER_ID \
  --chunk-size 50
```

### Command-line Arguments / コマンドライン引数

| Argument | Required | Description (EN) | 説明 (JP) |
|----------|----------|------------------|-----------|
| `--csv` | ✅ Yes | Path to input CSV file | 入力CSVファイルのパス |
| `--mapping` | ✅ Yes | Path to mapping YAML config file | マッピングYAML設定ファイルのパス |
| `--partner-id` | ✅ Yes | Partner organization ID | パートナー組織ID |
| `--api-base-url` | ❌ No | Gappy API base URL (default: from env or `https://api.gappy.jp`) | Gappy APIベースURL（デフォルト: 環境変数または`https://api.gappy.jp`） |
| `--api-key` | ❌ No | Gappy API key (default: from env `GAPPY_API_KEY`) | Gappy APIキー（デフォルト: 環境変数`GAPPY_API_KEY`） |
| `--chunk-size` | ❌ No | Number of activities per batch (default: 100) | バッチあたりのアクティビティ数（デフォルト: 100） |
| `--dry-run` | ❌ No | Validate and preview without sending to API | APIに送信せずに検証とプレビュー |
| `--max-rows` | ❌ No | Maximum rows to process (for testing) | 処理する最大行数（テスト用） |

---

## 🗂️ Mapping Configuration / マッピング設定

The mapping configuration file (YAML) defines how your CSV columns map to Gappy's activity schema.

マッピング設定ファイル（YAML）は、CSVカラムがGappyのアクティビティスキーマにどうマッピングされるかを定義します。

### Example Mapping Config / マッピング設定の例

```yaml
# examples/sample_mapping.yml

column_mapping:
  # Map Gappy field -> Your CSV column name
  id: "Activity ID"
  title: "Title"
  description: "Description"
  category: "Category"
  tags: "Tags"
  lat: "Latitude"
  lng: "Longitude"
  address: "Address"
  city: "City"
  country: "Country"
  duration_minutes: "Duration (minutes)"
  price_from: "Price From"
  price_to: "Price To"
  currency: "Currency"
  meeting_point: "Meeting Point"
  language: "Language"
  image_url: "Image URL"
  is_active: "Is Active"

defaults:
  # Default values when CSV cell is empty
  currency: "JPY"
  language: "en"
  is_active: true
  country: "Japan"

transforms:
  # Special transformations
  tags:
    type: "split_comma"  # Split "tag1, tag2" -> ["tag1", "tag2"]
  is_active:
    type: "bool_from_str"  # Convert "yes"/"no", "1"/"0" to boolean
```

### Creating Your Own Mapping / 独自のマッピングを作成

1. Copy the example mapping file:

```bash
cp examples/sample_mapping.yml my_mapping.yml
```

2. Edit `column_mapping` to match your CSV column names
3. Set appropriate `defaults` for your data
4. Add `transforms` if needed

---

## 📊 Gappy Activity Schema / Gappyアクティビティスキーマ

### Fields / フィールド

| Field | Type | Required | Description (EN) | 説明 (JP) |
|-------|------|----------|------------------|-----------|
| `id` | string | ❌ | External/partner activity ID | 外部/パートナーアクティビティID |
| `partner_id` | string | ✅ | Partner organization ID | パートナー組織ID |
| `title` | string | ✅ | Activity title | アクティビティタイトル |
| `description` | string | ❌ | Detailed description | 詳細説明 |
| `category` | string | ❌ | Category (e.g., Food, Culture, Nightlife) | カテゴリー（例: 食事、文化、ナイトライフ） |
| `tags` | list[string] | ❌ | Tags for search and categorization | 検索・分類用タグ |
| `lat` | float | ❌ | Latitude (-90 to 90) | 緯度（-90〜90） |
| `lng` | float | ❌ | Longitude (-180 to 180) | 経度（-180〜180） |
| `address` | string | ❌ | Street address | 住所 |
| `city` | string | ❌ | City name | 都市名 |
| `country` | string | ❌ | Country code or name | 国コードまたは国名 |
| `duration_minutes` | int | ❌ | Duration in minutes | 所要時間（分） |
| `price_from` | float | ❌ | Minimum price | 最低価格 |
| `price_to` | float | ❌ | Maximum price | 最高価格 |
| `currency` | string | ❌ | Currency code (e.g., JPY, USD) | 通貨コード（例: JPY、USD） |
| `meeting_point` | string | ❌ | Meeting point description | 集合場所の説明 |
| `language` | string | ❌ | Language code (e.g., en, ja) | 言語コード（例: en、ja） |
| `image_url` | string | ❌ | URL to activity image | アクティビティ画像のURL |
| `is_active` | boolean | ❌ | Whether activity is currently active | アクティビティが現在有効かどうか |

---

## 🔌 Gappy Import API / Gappy インポートAPI

### Endpoint / エンドポイント

```
POST https://api.gappy.jp/v1/import/activities
Authorization: Bearer <API_KEY>
Content-Type: application/json
```

### Request Body / リクエストボディ

```json
{
  "partner_id": "hotel_shibuya_001",
  "activities": [
    {
      "id": "A001",
      "title": "Short Shibuya Walking Tour",
      "description": "Explore Shibuya Crossing...",
      "category": "Culture",
      "tags": ["Walking", "Local"],
      ...
    }
  ]
}
```

### Response / レスポンス

```json
{
  "import_id": "imp_abc123",
  "received": 10,
  "inserted": 9,
  "skipped": 1,
  "errors": [
    {
      "row_index": 3,
      "message": "Missing title",
      "code": "VALIDATION_ERROR"
    }
  ]
}
```

---

## 🛠️ Development / 開発

### Project Structure / プロジェクト構造

```
gappy-csv-importer/
├── pyproject.toml           # Project configuration
├── README.md                # This file
├── .env.example             # Environment template
├── src/
│   └── gappy_import/
│       ├── __init__.py      # Package initialization
│       ├── __main__.py      # Module entrypoint
│       ├── cli.py           # CLI implementation
│       ├── config.py        # Mapping config models
│       ├── models.py        # GappyActivity schema
│       ├── mapper.py        # CSV → Activity mapping logic
│       ├── importer.py      # API client
│       ├── csv_reader.py    # CSV reading utilities
│       └── log_utils.py     # Logging helpers
└── examples/
    ├── sample_input.csv     # Sample CSV file
    ├── sample_mapping.yml   # Sample mapping config
    ├── run_dry_run.sh       # Dry-run example script
    └── run_import.sh        # Import example script
```

### Adding New Fields / 新しいフィールドの追加

To add a new field to the Gappy activity schema:

1. **Update `models.py`**: Add the field to `GappyActivity` class
2. **Update mapping config**: Add the field to your YAML mapping file
3. **Update mapper** (if needed): Add type conversion logic in `mapper.py`

### Adding New Transformations / 新しい変換の追加

To add a new transformation type:

1. **Update `config.py`**: Add new type to `FieldTransform.type` enum
2. **Implement logic**: Add transformation logic in `FieldTransform.apply()` method

---

## ⚠️ Limitations & Future Improvements / 制限と今後の改善

### Current Limitations / 現在の制限

- This is a **v0 draft tool** designed as a workflow prototype
- Mock API endpoint (production endpoint may have different behavior)
- Limited validation (basic type checking only)
- No image upload support (only URLs)
- Single language per activity

### Future Improvements / 今後の改善予定

- Multi-language support (title/description in multiple languages)
- Image file upload from local paths
- More sophisticated validation rules
- Support for activity scheduling/availability
- Incremental updates (update existing activities)
- CSV export functionality

---

## 📝 License / ライセンス

This project is provided as-is for Gappy partners.

---

## 💬 Support / サポート

For questions or issues:

- **EN**: Contact Gappy support team
- **JP**: Gappyサポートチームにお問い合わせください

---

## 🎯 B08 - Integration - CSV Import Tool

This project corresponds to:

**B08 – Integration – CSV Import Tool**

> **EN**: Build a CLI/script tool that converts partner-provided CSV (activities) into Gappy's activity schema and sends it to a mock/import API.
>
> **JP**: 宿泊施設やDMOが提供するアクティビティCSVをGappyのアクティビティスキーマにマッピングし、モック/インポートAPIに送信できるCLI/スクリプトツールを作成する。

---

**Built with ❤️ for Gappy partners**
