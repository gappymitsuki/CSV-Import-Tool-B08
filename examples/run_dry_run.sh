#!/usr/bin/env bash
# Dry-run example: Validate and preview CSV import without sending to API
# ドライラン例: APIに送信せずにCSVインポートを検証・プレビュー

set -euo pipefail

# Set API configuration (not used in dry-run, but can be loaded from .env)
# API設定を設定（ドライランでは使用されませんが、.envからロード可能）
export GAPPY_API_KEY="${GAPPY_API_KEY:-YOUR_API_KEY_HERE}"
export GAPPY_BASE_URL="${GAPPY_BASE_URL:-https://api.gappy.jp}"

# Run the importer in dry-run mode
# インポーターをドライランモードで実行
echo "Running Gappy CSV Importer in DRY-RUN mode..."
echo "ドライランモードでGappy CSVインポーターを実行中..."
echo ""

python -m gappy_import \
  --csv examples/sample_input.csv \
  --mapping examples/sample_mapping.yml \
  --partner-id hotel_shibuya_001 \
  --dry-run \
  --max-rows 100

echo ""
echo "Dry-run completed! / ドライラン完了！"
