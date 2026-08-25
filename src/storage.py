import sqlite3
import pandas as pd
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
from src.config import Config
from src.models import PriceRecord

class StorageManager:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Config.DATABASE_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS price_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    url TEXT NOT NULL,
                    current_price REAL NOT NULL,
                    original_price REAL,
                    currency TEXT DEFAULT 'USD',
                    in_stock INTEGER DEFAULT 1,
                    discount_percentage REAL DEFAULT 0.0,
                    timestamp TEXT NOT NULL
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_prod_time ON price_history (product_id, timestamp)")
            conn.commit()

    def save_record(self, record: PriceRecord):
        with self._get_connection() as conn:
            conn.execute("""
                INSERT INTO price_history (
                    product_id, product_name, url, current_price,
                    original_price, currency, in_stock, discount_percentage, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record.product_id,
                record.product_name,
                record.url,
                record.current_price,
                record.original_price,
                record.currency,
                1 if record.in_stock else 0,
                record.discount_percentage,
                record.timestamp.isoformat()
            ))
            conn.commit()

    def get_latest_price(self, product_id: str) -> Optional[float]:
        with self._get_connection() as conn:
            cursor = conn.execute("""
                SELECT current_price FROM price_history
                WHERE product_id = ?
                ORDER BY id DESC LIMIT 1
            """, (product_id,))
            row = cursor.fetchone()
            return row["current_price"] if row else None

    def get_all_time_low(self, product_id: str) -> Optional[float]:
        with self._get_connection() as conn:
            cursor = conn.execute("""
                SELECT MIN(current_price) as min_price FROM price_history
                WHERE product_id = ?
            """, (product_id,))
            row = cursor.fetchone()
            return row["min_price"] if row and row["min_price"] is not None else None

    def get_product_summary(self) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.execute("""
                SELECT 
                    product_id,
                    product_name,
                    url,
                    current_price as latest_price,
                    original_price,
                    discount_percentage,
                    in_stock,
                    timestamp as last_scraped
                FROM price_history
                WHERE id IN (
                    SELECT MAX(id) FROM price_history GROUP BY product_id
                )
                ORDER BY timestamp DESC
            """)
            rows = cursor.fetchall()
            return [dict(r) for r in rows]

    def export_to_csv(self, filename: Optional[str] = None) -> Path:
        filename = filename or f"price_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        out_path = Config.EXPORTS_DIR / filename
        with self._get_connection() as conn:
            df = pd.read_sql_query("SELECT * FROM price_history ORDER BY id DESC", conn)
            df.to_csv(out_path, index=False)
        return out_path

    def export_to_excel(self, filename: Optional[str] = None) -> Path:
        filename = filename or f"price_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        out_path = Config.EXPORTS_DIR / filename
        with self._get_connection() as conn:
            df = pd.read_sql_query("SELECT * FROM price_history ORDER BY id DESC", conn)
            df.to_excel(out_path, index=False, engine="openpyxl")
        return out_path
