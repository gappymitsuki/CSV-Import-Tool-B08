"""
Logging Utilities
ロギングユーティリティ

Simple utilities for formatted console output and logging.
フォーマットされたコンソール出力とロギングのためのシンプルなユーティリティ。
"""

import sys
from typing import Any, Dict, List


# ANSI color codes for terminal output
# ターミナル出力用のANSIカラーコード
class Colors:
    """ANSI color codes"""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GRAY = "\033[90m"


def print_info(message: str) -> None:
    """
    Print info message
    情報メッセージを出力

    Args:
        message: Message to print
    """
    print(f"{Colors.BLUE}ℹ{Colors.RESET} {message}")


def print_success(message: str) -> None:
    """
    Print success message
    成功メッセージを出力

    Args:
        message: Message to print
    """
    print(f"{Colors.GREEN}✓{Colors.RESET} {message}")


def print_warning(message: str) -> None:
    """
    Print warning message
    警告メッセージを出力

    Args:
        message: Message to print
    """
    print(f"{Colors.YELLOW}⚠{Colors.RESET} {message}")


def print_error(message: str) -> None:
    """
    Print error message
    エラーメッセージを出力

    Args:
        message: Message to print
    """
    print(f"{Colors.RED}✗{Colors.RESET} {message}", file=sys.stderr)


def print_section(title: str) -> None:
    """
    Print section header
    セクションヘッダーを出力

    Args:
        title: Section title
    """
    print(f"\n{Colors.BOLD}{Colors.CYAN}{title}{Colors.RESET}")
    print("=" * 60)


def print_summary(stats: Dict[str, Any]) -> None:
    """
    Print import summary statistics
    インポートサマリー統計を出力

    Args:
        stats: Dictionary containing statistics
    """
    print_section("Import Summary / インポート概要")

    for key, value in stats.items():
        # Format key nicely
        # キーを見やすくフォーマット
        display_key = key.replace("_", " ").title()
        print(f"  {Colors.BOLD}{display_key}:{Colors.RESET} {value}")


def print_mapping_errors(errors: List[Dict[str, Any]], max_display: int = 10) -> None:
    """
    Print mapping errors in a readable format
    マッピングエラーを読みやすい形式で出力

    Args:
        errors: List of error dictionaries
        max_display: Maximum number of errors to display (default: 10)
    """
    if not errors:
        return

    print_section(f"Mapping Errors ({len(errors)} total) / マッピングエラー")

    # Display up to max_display errors
    # 最大max_display個のエラーを表示
    for i, error in enumerate(errors[:max_display], start=1):
        row_index = error.get("row_index", "?")
        error_msg = error.get("error", "Unknown error")

        print(f"\n  {Colors.RED}Error {i}:{Colors.RESET}")
        print(f"    Row: {row_index}")
        print(f"    Message: {error_msg}")

        # Optionally show row data (first 3 fields only for brevity)
        # オプションで行データを表示（簡潔にするため最初の3フィールドのみ）
        if "row_data" in error and error["row_data"]:
            row_data = error["row_data"]
            row_preview = {k: v for k, v in list(row_data.items())[:3]}
            print(f"    Row data preview: {row_preview}")

    # Show count if more errors exist
    # より多くのエラーが存在する場合はカウントを表示
    if len(errors) > max_display:
        remaining = len(errors) - max_display
        print(f"\n  {Colors.GRAY}... and {remaining} more errors{Colors.RESET}")


def print_import_results(results: Dict[str, Any]) -> None:
    """
    Print API import results
    APIインポート結果を出力

    Args:
        results: Results dictionary from import operation
    """
    print_section("Import Results / インポート結果")

    # Overall statistics
    # 全体統計
    print(f"\n  {Colors.BOLD}Batches processed:{Colors.RESET} {results.get('total_batches', 0)}")
    print(f"  {Colors.BOLD}Total received:{Colors.RESET} {results.get('total_received', 0)}")
    print(f"  {Colors.GREEN}✓ Inserted:{Colors.RESET} {results.get('total_inserted', 0)}")
    print(f"  {Colors.YELLOW}⊘ Skipped:{Colors.RESET} {results.get('total_skipped', 0)}")

    # Show errors if any
    # エラーがある場合は表示
    errors = results.get("errors", [])
    if errors:
        print(f"\n  {Colors.RED}✗ Errors:{Colors.RESET} {len(errors)}")
        for i, error in enumerate(errors[:5], start=1):  # Show first 5 errors
            if isinstance(error, dict):
                batch_num = error.get("batch_num", "?")
                error_msg = error.get("error", error.get("message", "Unknown error"))
                print(f"    {i}. Batch {batch_num}: {error_msg}")

        if len(errors) > 5:
            print(f"    {Colors.GRAY}... and {len(errors) - 5} more errors{Colors.RESET}")


def print_dry_run_preview(activities: List[Any], max_display: int = 3) -> None:
    """
    Print preview of activities for dry-run mode
    ドライランモード用のアクティビティプレビューを出力

    Args:
        activities: List of GappyActivity objects
        max_display: Number of activities to display (default: 3)
    """
    import json

    print_section(f"Activity Preview (showing {min(max_display, len(activities))} of {len(activities)})")

    for i, activity in enumerate(activities[:max_display], start=1):
        print(f"\n  {Colors.BOLD}Activity {i}:{Colors.RESET}")

        # Convert activity to dict and pretty print
        # アクティビティを辞書に変換してきれいに出力
        if hasattr(activity, "model_dump"):
            activity_dict = activity.model_dump(mode="json", exclude_none=True)
        else:
            activity_dict = dict(activity)

        # Pretty print JSON with indentation
        # インデントを使用してJSONをきれいに出力
        json_str = json.dumps(activity_dict, indent=2, ensure_ascii=False)

        # Indent each line for better readability
        # 読みやすさのために各行をインデント
        for line in json_str.split("\n"):
            print(f"    {line}")
