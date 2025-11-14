#!/usr/bin/env bash
# Import example: Send CSV activities to Gappy API
# インポート例: CSVアクティビティをGappy APIに送信

set -euo pipefail

# Load API configuration from .env file or environment
# .envファイルまたは環境からAPI設定をロード
if [ -f .env ]; then
  echo "Loading configuration from .env file..."
  echo ".envファイルから設定をロード中..."
  source .env
fi

# Verify API key is set
# APIキーが設定されていることを確認
if [ -z "${GAPPY_API_KEY:-}" ] || [ "${GAPPY_API_KEY}" = "YOUR_API_KEY_HERE" ]; then
  echo "ERROR: GAPPY_API_KEY is not set or is still using placeholder value."
  echo "エラー: GAPPY_API_KEYが設定されていないか、プレースホルダー値のままです。"
  echo ""
  echo "Please set your API key in .env file or export it:"
  echo ".envファイルでAPIキーを設定するか、エクスポートしてください:"
  echo "  export GAPPY_API_KEY=your_actual_api_key"
  exit 1
fi

# Set default base URL if not provided
# 指定されていない場合はデフォルトのベースURLを設定
export GAPPY_BASE_URL="${GAPPY_BASE_URL:-https://api.gappy.jp}"

# Run the importer in import mode
# インポーターをインポートモードで実行
echo "Running Gappy CSV Importer in IMPORT mode..."
echo "インポートモードでGappy CSVインポーターを実行中..."
echo "API endpoint: ${GAPPY_BASE_URL}"
echo ""

python -m gappy_import \
  --csv examples/sample_input.csv \
  --mapping examples/sample_mapping.yml \
  --partner-id hotel_shibuya_001 \
  --chunk-size 50

echo ""
echo "Import completed! / インポート完了！"
