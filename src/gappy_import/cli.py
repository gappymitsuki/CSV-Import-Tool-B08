"""
Gappy CSV Importer CLI
Gappy CSVインポーターCLI

Command-line interface for importing partner CSV files into Gappy.
パートナーCSVファイルをGappyにインポートするためのコマンドラインインターフェース。
"""

import argparse
import sys
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
import os

from .config import load_mapping_config
from .csv_reader import CSVReader
from .mapper import ActivityMapper
from .importer import GappyImporter, import_activities_in_batches
from .log_utils import (
    print_info,
    print_success,
    print_warning,
    print_error,
    print_section,
    print_summary,
    print_mapping_errors,
    print_import_results,
    print_dry_run_preview,
)


def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments
    コマンドライン引数を解析

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="Import partner activity CSV files into Gappy platform. "
        "パートナーアクティビティCSVファイルをGappyプラットフォームにインポートします。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples / 使用例:

  # Dry-run: validate CSV without importing / ドライラン: インポートせずに検証
  python -m gappy_import \\
    --csv examples/sample_input.csv \\
    --mapping examples/sample_mapping.yml \\
    --partner-id hotel_shibuya_001 \\
    --dry-run

  # Import to API / APIにインポート
  python -m gappy_import \\
    --csv examples/sample_input.csv \\
    --mapping examples/sample_mapping.yml \\
    --partner-id hotel_shibuya_001 \\
    --chunk-size 50
        """,
    )

    # Required arguments / 必須引数
    parser.add_argument(
        "--csv",
        type=Path,
        required=True,
        help="Path to input CSV file / 入力CSVファイルのパス",
    )

    parser.add_argument(
        "--mapping",
        type=Path,
        required=True,
        help="Path to mapping configuration YAML file / マッピング設定YAMLファイルのパス",
    )

    parser.add_argument(
        "--partner-id",
        type=str,
        required=True,
        help="Partner organization ID / パートナー組織ID",
    )

    # Optional arguments / オプション引数
    parser.add_argument(
        "--api-base-url",
        type=str,
        default=None,
        help="Gappy API base URL (default: from env GAPPY_BASE_URL or https://api.gappy.jp) / "
        "Gappy APIベースURL（デフォルト: 環境変数GAPPY_BASE_URLまたはhttps://api.gappy.jp）",
    )

    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="Gappy API key (default: from env GAPPY_API_KEY) / "
        "Gappy APIキー（デフォルト: 環境変数GAPPY_API_KEY）",
    )

    parser.add_argument(
        "--chunk-size",
        type=int,
        default=100,
        help="Number of activities per API request batch (default: 100) / "
        "APIリクエストバッチあたりのアクティビティ数（デフォルト: 100）",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview without sending to API / APIに送信せずに検証とプレビュー",
    )

    parser.add_argument(
        "--max-rows",
        type=int,
        default=None,
        help="Maximum number of CSV rows to process (for testing) / "
        "処理するCSV行の最大数（テスト用）",
    )

    return parser.parse_args()


def get_api_config(args: argparse.Namespace) -> tuple[str, str]:
    """
    Get API configuration from args or environment
    引数または環境からAPI設定を取得

    Args:
        args: Parsed command-line arguments

    Returns:
        Tuple of (api_base_url, api_key)

    Raises:
        ValueError: If required API configuration is missing
    """
    # Load environment variables from .env file if present
    # .envファイルが存在する場合は環境変数をロード
    load_dotenv()

    # API Base URL: CLI arg > env var > default
    # API ベースURL: CLIの引数 > 環境変数 > デフォルト
    api_base_url = (
        args.api_base_url
        or os.getenv("GAPPY_BASE_URL")
        or "https://api.gappy.jp"
    )

    # API Key: CLI arg > env var
    # APIキー: CLIの引数 > 環境変数
    api_key = args.api_key or os.getenv("GAPPY_API_KEY")

    if not args.dry_run and not api_key:
        raise ValueError(
            "API key is required for import mode. "
            "Set GAPPY_API_KEY environment variable or use --api-key option. "
            "インポートモードにはAPIキーが必要です。"
            "環境変数GAPPY_API_KEYを設定するか、--api-keyオプションを使用してください。"
        )

    return api_base_url, api_key or "DUMMY_KEY_FOR_DRY_RUN"


def main() -> int:
    """
    Main CLI entrypoint
    メインCLIエントリーポイント

    Returns:
        Exit code (0 for success, 1 for error)
    """
    try:
        # Parse arguments / 引数を解析
        args = parse_args()

        # Display banner / バナーを表示
        print_section("Gappy CSV Importer / Gappy CSVインポーター")
        print_info(f"CSV file: {args.csv}")
        print_info(f"Mapping config: {args.mapping}")
        print_info(f"Partner ID: {args.partner_id}")

        if args.dry_run:
            print_warning("DRY-RUN MODE: No data will be sent to API / データはAPIに送信されません")

        # Load mapping configuration / マッピング設定をロード
        print_info("Loading mapping configuration... / マッピング設定をロード中...")
        mapping_config = load_mapping_config(args.mapping)
        print_success(f"Loaded mapping for {len(mapping_config.column_mapping)} fields")

        # Initialize CSV reader / CSVリーダーを初期化
        print_info("Reading CSV file... / CSVファイルを読み込み中...")
        csv_reader = CSVReader(args.csv, max_rows=args.max_rows)

        # Read all rows / 全ての行を読み込み
        rows = list(csv_reader.read_rows())
        print_success(f"Read {len(rows)} rows from CSV")

        if not rows:
            print_warning("No rows found in CSV file. Exiting. / CSVファイルに行が見つかりません。終了します。")
            return 0

        # Map CSV rows to GappyActivity objects / CSV行をGappyActivityオブジェクトにマッピング
        print_info("Mapping CSV rows to Gappy activities... / CSV行をGappyアクティビティにマッピング中...")
        mapper = ActivityMapper(mapping_config, args.partner_id)

        activities = []
        mapping_errors = []

        for idx, row in enumerate(rows, start=1):
            try:
                activity = mapper.map_row(row, idx)
                activities.append(activity)
            except Exception as e:
                mapping_errors.append(
                    {
                        "row_index": idx,
                        "row_data": row,
                        "error": str(e),
                    }
                )

        # Display mapping summary / マッピングサマリーを表示
        print_success(f"Successfully mapped {len(activities)} activities")

        if mapping_errors:
            print_warning(f"Failed to map {len(mapping_errors)} rows")
            print_mapping_errors(mapping_errors, max_display=10)

        # Exit if no valid activities / 有効なアクティビティがない場合は終了
        if not activities:
            print_error("No valid activities to import. Exiting. / インポートする有効なアクティビティがありません。終了します。")
            return 1

        # DRY-RUN mode: preview and exit / ドライランモード: プレビューして終了
        if args.dry_run:
            print_dry_run_preview(activities, max_display=3)

            # Print summary statistics / サマリー統計を出力
            print_summary(
                {
                    "total_rows": len(rows),
                    "valid_activities": len(activities),
                    "mapping_errors": len(mapping_errors),
                }
            )

            print_success("Dry-run completed successfully! / ドライランが正常に完了しました！")
            return 0

        # IMPORT mode: send to API / インポートモード: APIに送信
        print_section("Importing to Gappy API / Gappy APIにインポート中")

        # Get API configuration / API設定を取得
        api_base_url, api_key = get_api_config(args)
        print_info(f"API endpoint: {api_base_url}")

        # Initialize importer / インポーターを初期化
        importer = GappyImporter(api_base_url, api_key)

        # Import in batches / バッチでインポート
        print_info(f"Importing {len(activities)} activities in batches of {args.chunk_size}...")

        results = import_activities_in_batches(
            importer,
            activities,
            args.partner_id,
            chunk_size=args.chunk_size,
        )

        # Display import results / インポート結果を表示
        print_import_results(results)

        # Final summary / 最終サマリー
        print_summary(
            {
                "total_csv_rows": len(rows),
                "valid_activities": len(activities),
                "mapping_errors": len(mapping_errors),
                "api_inserted": results.get("total_inserted", 0),
                "api_skipped": results.get("total_skipped", 0),
                "api_errors": len(results.get("errors", [])),
            }
        )

        # Determine success / 成功を判定
        if results.get("total_inserted", 0) > 0:
            print_success("Import completed! / インポートが完了しました！")
            return 0
        else:
            print_warning("Import completed but no activities were inserted. / インポートが完了しましたが、アクティビティは挿入されませんでした。")
            return 1

    except KeyboardInterrupt:
        print_error("\nOperation cancelled by user. / ユーザーによって操作がキャンセルされました。")
        return 130
    except Exception as e:
        print_error(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
