"""
Gappy Activity Schema Models
Gappyアクティビティスキーマのモデル定義

Defines the GappyActivity data model used for importing partner activities.
パートナーアクティビティをインポートするためのGappyActivityデータモデルを定義します。
"""

from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class GappyActivity(BaseModel):
    """
    Gappy Activity Schema

    Represents a single activity that can be imported into the Gappy platform.
    Gappyプラットフォームにインポート可能なアクティビティを表します。
    """

    # Identifiers / 識別子
    id: Optional[str] = Field(None, description="External or partner activity ID")
    partner_id: str = Field(..., description="Partner organization ID (required)")

    # Basic information / 基本情報
    title: str = Field(..., min_length=1, description="Activity title (required)")
    description: Optional[str] = Field(None, description="Detailed description of the activity")
    category: Optional[str] = Field(None, description="Activity category (e.g., Food, Culture, Nightlife)")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization and search")

    # Location / 位置情報
    lat: Optional[float] = Field(None, ge=-90, le=90, description="Latitude")
    lng: Optional[float] = Field(None, ge=-180, le=180, description="Longitude")
    address: Optional[str] = Field(None, description="Street address")
    city: Optional[str] = Field(None, description="City name")
    country: Optional[str] = Field(None, description="Country code or name")

    # Activity details / アクティビティ詳細
    duration_minutes: Optional[int] = Field(None, ge=0, description="Duration in minutes")
    price_from: Optional[float] = Field(None, ge=0, description="Minimum price")
    price_to: Optional[float] = Field(None, ge=0, description="Maximum price")
    currency: Optional[str] = Field(None, description="Currency code (e.g., JPY, USD)")
    meeting_point: Optional[str] = Field(None, description="Meeting point description")
    language: Optional[str] = Field(None, description="Language code (e.g., en, ja)")
    image_url: Optional[str] = Field(None, description="URL to activity image")

    # Status / ステータス
    is_active: bool = Field(True, description="Whether the activity is currently active")

    @field_validator('tags', mode='before')
    @classmethod
    def ensure_tags_list(cls, v):
        """
        Ensure tags is always a list
        tagsが常にリストであることを保証
        """
        if v is None:
            return []
        if isinstance(v, str):
            # If a single string is provided, convert to list
            # 文字列が提供された場合はリストに変換
            return [v] if v.strip() else []
        return v

    @field_validator('price_to')
    @classmethod
    def validate_price_range(cls, v, info):
        """
        Ensure price_to is not less than price_from
        price_toがprice_fromより小さくないことを確認
        """
        if v is not None and info.data.get('price_from') is not None:
            if v < info.data['price_from']:
                raise ValueError('price_to must be greater than or equal to price_from')
        return v

    class Config:
        # Allow extra fields to be ignored rather than raising an error
        # 追加フィールドをエラーではなく無視する
        extra = 'ignore'
        # Generate example schema
        json_schema_extra = {
            "example": {
                "id": "A001",
                "partner_id": "hotel_shibuya_001",
                "title": "Short Shibuya Walking Tour",
                "description": "Explore Shibuya Crossing and nearby backstreets.",
                "category": "Culture",
                "tags": ["Walking", "Local", "Photo"],
                "lat": 35.6591,
                "lng": 139.7004,
                "address": "Shibuya Station",
                "city": "Tokyo",
                "country": "Japan",
                "duration_minutes": 60,
                "price_from": 2000.0,
                "price_to": 4000.0,
                "currency": "JPY",
                "meeting_point": "In front of Hachiko statue",
                "language": "en",
                "image_url": "https://example.com/image1.jpg",
                "is_active": True
            }
        }
