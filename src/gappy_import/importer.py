"""
Gappy API Importer Client
GappyのAPIインポータークライアント

HTTP client for sending activity data to Gappy's import API endpoint.
GappyのインポートAPIエンドポイントにアクティビティデータを送信するためのHTTPクライアント。
"""

from typing import List, Dict, Any
import httpx

from .models import GappyActivity


class ImportError(Exception):
    """
    Raised when an import request to Gappy API fails
    Gappy APIへのインポートリクエストが失敗した場合に発生
    """

    pass


class GappyImporter:
    """
    Client for Gappy activity import API
    Gappyアクティビティインポート用のAPIクライアント
    """

    def __init__(self, api_base_url: str, api_key: str, timeout: int = 30):
        """
        Initialize Gappy API client
        Gappy APIクライアントを初期化

        Args:
            api_base_url: Base URL for Gappy API (e.g., https://api.gappy.jp)
            api_key: API key for authentication
            timeout: Request timeout in seconds (default: 30)
        """
        self.api_base_url = api_base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

        # Construct import endpoint URL
        # インポートエンドポイントのURLを構築
        self.import_endpoint = f"{self.api_base_url}/v1/import/activities"

    def import_activities(
        self, activities: List[GappyActivity], partner_id: str
    ) -> Dict[str, Any]:
        """
        Send a batch of activities to Gappy import API
        GappyのインポートAPIにアクティビティをまとめて送信する

        Args:
            activities: List of GappyActivity objects to import
            partner_id: Partner organization ID

        Returns:
            API response as dictionary containing:
            - import_id: Unique import batch ID
            - received: Number of activities received
            - inserted: Number of activities successfully inserted
            - skipped: Number of activities skipped
            - errors: List of error details

        Raises:
            ImportError: If the API request fails or returns non-2xx status
        """
        if not activities:
            raise ImportError("No activities to import / インポートするアクティビティがありません")

        # Build request payload
        # リクエストペイロードを構築
        payload = {
            "partner_id": partner_id,
            "activities": [activity.model_dump(mode="json", exclude_none=True) for activity in activities],
        }

        # Prepare headers
        # ヘッダーを準備
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            # Send POST request to import endpoint
            # インポートエンドポイントにPOSTリクエストを送信
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(
                    self.import_endpoint,
                    json=payload,
                    headers=headers,
                )

                # Check for successful response (2xx status codes)
                # 成功レスポンスを確認（2xxステータスコード）
                if response.status_code >= 200 and response.status_code < 300:
                    return response.json()

                # Handle error responses
                # エラーレスポンスを処理
                error_detail = ""
                try:
                    error_data = response.json()
                    error_detail = error_data.get("message", str(error_data))
                except Exception:
                    error_detail = response.text

                raise ImportError(
                    f"API request failed with status {response.status_code}: {error_detail}"
                )

        except httpx.TimeoutException as e:
            raise ImportError(f"Request timeout after {self.timeout}s: {e}")
        except httpx.RequestError as e:
            raise ImportError(f"Network request error: {e}")
        except Exception as e:
            if isinstance(e, ImportError):
                raise
            raise ImportError(f"Unexpected error during import: {e}")


def chunk_activities(
    activities: List[GappyActivity], chunk_size: int
) -> List[List[GappyActivity]]:
    """
    Split activities list into chunks for batch processing
    バッチ処理のためにアクティビティリストをチャンクに分割

    Args:
        activities: List of all activities
        chunk_size: Maximum number of activities per chunk

    Returns:
        List of activity chunks

    Example:
        >>> activities = [activity1, activity2, activity3, activity4, activity5]
        >>> chunks = chunk_activities(activities, chunk_size=2)
        >>> len(chunks)
        3
        >>> len(chunks[0])
        2
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    chunks = []
    for i in range(0, len(activities), chunk_size):
        chunk = activities[i : i + chunk_size]
        chunks.append(chunk)

    return chunks


def import_activities_in_batches(
    importer: GappyImporter,
    activities: List[GappyActivity],
    partner_id: str,
    chunk_size: int = 100,
) -> Dict[str, Any]:
    """
    Import activities in batches and aggregate results
    アクティビティをバッチでインポートし、結果を集約

    Args:
        importer: GappyImporter instance
        activities: List of all activities to import
        partner_id: Partner organization ID
        chunk_size: Number of activities per batch (default: 100)

    Returns:
        Aggregated results dictionary containing:
        - total_batches: Number of batches processed
        - total_received: Total activities sent
        - total_inserted: Total activities successfully inserted
        - total_skipped: Total activities skipped
        - batch_results: List of individual batch results
        - errors: Aggregated list of errors
    """
    chunks = chunk_activities(activities, chunk_size)

    aggregated_results = {
        "total_batches": len(chunks),
        "total_received": 0,
        "total_inserted": 0,
        "total_skipped": 0,
        "batch_results": [],
        "errors": [],
    }

    for batch_num, chunk in enumerate(chunks, start=1):
        try:
            # Import this batch
            # このバッチをインポート
            result = importer.import_activities(chunk, partner_id)

            # Aggregate statistics
            # 統計を集約
            aggregated_results["total_received"] += result.get("received", len(chunk))
            aggregated_results["total_inserted"] += result.get("inserted", 0)
            aggregated_results["total_skipped"] += result.get("skipped", 0)

            # Collect batch-specific errors
            # バッチ固有のエラーを収集
            if "errors" in result and result["errors"]:
                aggregated_results["errors"].extend(result["errors"])

            # Store batch result
            # バッチ結果を保存
            aggregated_results["batch_results"].append(
                {
                    "batch_num": batch_num,
                    "chunk_size": len(chunk),
                    "result": result,
                }
            )

        except ImportError as e:
            # If a batch fails, record the error and continue
            # バッチが失敗した場合、エラーを記録して続行
            aggregated_results["errors"].append(
                {
                    "batch_num": batch_num,
                    "error": str(e),
                }
            )

    return aggregated_results
