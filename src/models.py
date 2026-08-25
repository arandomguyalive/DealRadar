from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl

class ProductTarget(BaseModel):
    """Product configuration to be tracked."""
    id: str
    name: str
    url: str
    target_price: float = Field(..., description="Target threshold price for alert triggers")
    category: Optional[str] = "General"
    currency: str = "USD"
    selector_price: Optional[str] = None
    selector_title: Optional[str] = None

class PriceRecord(BaseModel):
    """Historical record of a scraped price point."""
    product_id: str
    product_name: str
    url: str
    current_price: float
    original_price: Optional[float] = None
    currency: str = "USD"
    in_stock: bool = True
    discount_percentage: Optional[float] = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ScrapeResult(BaseModel):
    """Outcome of a scrape operation."""
    success: bool
    product_id: str
    title: Optional[str] = None
    price: Optional[float] = None
    original_price: Optional[float] = None
    currency: str = "USD"
    in_stock: bool = True
    error_message: Optional[str] = None
    scraped_at: datetime = Field(default_factory=datetime.utcnow)

class AlertEvent(BaseModel):
    """Generated alert when price hits target threshold."""
    product_id: str
    product_name: str
    url: str
    old_price: Optional[float] = None
    new_price: float
    target_price: float
    discount_pct: float
    triggered_at: datetime = Field(default_factory=datetime.utcnow)
