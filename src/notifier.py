import httpx
from typing import Optional
from src.config import Config
from src.models import AlertEvent

class Notifier:
    def __init__(self):
        self.discord_url = Config.DISCORD_WEBHOOK_URL
        self.tg_token = Config.TELEGRAM_BOT_TOKEN
        self.tg_chat_id = Config.TELEGRAM_CHAT_ID

    async def send_alert(self, alert: AlertEvent) -> bool:
        """Dispatches alerts across all configured channels."""
        results = []
        if self.discord_url:
            res = await self._send_discord(alert)
            results.append(res)
        if self.tg_token and self.tg_chat_id:
            res = await self._send_telegram(alert)
            results.append(res)
        return any(results) if results else False

    async def _send_discord(self, alert: AlertEvent) -> bool:
        embed = {
            "title": "🚨 Price Drop Alert!",
            "description": f"**[{alert.product_name}]({alert.url})** hit target price threshold!",
            "color": 0x00F5FF,  # Cyber Cyan
            "fields": [
                {"name": "Current Price", "value": f"${alert.new_price:.2f}", "inline": True},
                {"name": "Target Price", "value": f"${alert.target_price:.2f}", "inline": True},
                {"name": "Discount", "value": f"-{alert.discount_pct:.1f}%", "inline": True},
            ],
            "footer": {"text": "DealRadar Engine • Automated E-Commerce Monitor"},
            "timestamp": alert.triggered_at.isoformat()
        }
        payload = {"username": "DealRadar Bot", "embeds": [embed]}
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(self.discord_url, json=payload)
                return resp.status_code in (200, 204)
        except Exception as e:
            print(f"[Notifier] Discord Error: {e}")
            return False

    async def _send_telegram(self, alert: AlertEvent) -> bool:
        message = (
            f"🚨 *DealRadar Alert!*\n\n"
            f"📦 *{alert.product_name}*\n"
            f"💰 *Current Price:* `${alert.new_price:.2f}`\n"
            f"🎯 *Target Price:* `${alert.target_price:.2f}`\n"
            f"📉 *Discount:* `-{alert.discount_pct:.1f}%`\n\n"
            f"[View Deal on Store]({alert.url})"
        )
        url = f"https://api.telegram.org/bot{self.tg_token}/sendMessage"
        payload = {
            "chat_id": self.tg_chat_id,
            "text": message,
            "parse_mode": "Markdown",
            "disable_web_page_preview": False
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(url, json=payload)
                return resp.status_code == 200
        except Exception as e:
            print(f"[Notifier] Telegram Error: {e}")
            return False
