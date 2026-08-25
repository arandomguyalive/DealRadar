import re
import asyncio
import random
from typing import Optional
from playwright.async_api import async_playwright, Page, BrowserContext
from src.config import Config
from src.models import ProductTarget, ScrapeResult

class ScraperEngine:
    def __init__(self):
        self.headless = Config.HEADLESS
        self.user_agent = Config.USER_AGENT

    @staticmethod
    def _clean_price(price_str: str) -> Optional[float]:
        """Extracts float price from various currency string formats."""
        if not price_str:
            return None
        # Extract digits with optional decimal point
        match = re.search(r"([0-9]+(?:,[0-9]{3})*(?:\.[0-9]{1,2})?)", price_str)
        if match:
            clean_str = match.group(1).replace(",", "")
            try:
                val = float(clean_str)
                return val if val > 0 else None
            except ValueError:
                return None
        return None

    async def scrape_product(self, target: ProductTarget) -> ScrapeResult:
        """Scrapes a single product URL using Playwright headless browser."""
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-infobars",
                ]
            )
            context: BrowserContext = await browser.new_context(
                user_agent=self.user_agent,
                viewport={"width": 1920, "height": 1080},
                locale="en-US"
            )
            
            page: Page = await context.new_page()
            
            # Anti-detection script override
            await page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)

            try:
                # Human delay jitter
                await asyncio.sleep(random.uniform(Config.MIN_DELAY, Config.MAX_DELAY))
                
                await page.goto(
                    target.url,
                    timeout=Config.REQUEST_TIMEOUT_SEC * 1000,
                    wait_until="domcontentloaded"
                )

                await page.wait_for_timeout(1000)

                # 1. Extract Title
                title = target.name
                if target.selector_title:
                    title_elem = await page.query_selector(target.selector_title)
                    if title_elem:
                        text = await title_elem.inner_text()
                        if text.strip():
                            title = text.strip()
                else:
                    common_title_selectors = [
                        "#productTitle", "h1.product-title", "h1[itemprop='name']",
                        ".product_main h1", "h1.title", "h1", ".product-name"
                    ]
                    for sel in common_title_selectors:
                        elem = await page.query_selector(sel)
                        if elem:
                            text = await elem.inner_text()
                            if text and len(text.strip()) > 3:
                                title = text.strip()
                                break

                # 2. Extract Price
                price = None
                if target.selector_price:
                    price_elem = await page.query_selector(target.selector_price)
                    if price_elem:
                        raw_price = await price_elem.inner_text()
                        price = self._clean_price(raw_price)

                if price is None:
                    common_price_selectors = [
                        ".price_color", "p.price_color", ".a-price .a-offscreen",
                        "#priceblock_ourprice", "#priceblock_dealprice", ".price-current",
                        "span[itemprop='price']", ".product-price", ".price",
                        ".sale-price", "[data-test='product-price']"
                    ]
                    for sel in common_price_selectors:
                        elem = await page.query_selector(sel)
                        if elem:
                            raw = await elem.inner_text()
                            parsed = self._clean_price(raw)
                            if parsed and parsed > 0:
                                price = parsed
                                break

                # 3. Check Stock Status
                in_stock = True
                stock_text = await page.content()
                if re.search(r"out of stock|currently unavailable|sold out", stock_text, re.I):
                    in_stock = False

                await browser.close()

                if price is not None:
                    return ScrapeResult(
                        success=True,
                        product_id=target.id,
                        title=title,
                        price=price,
                        currency=target.currency,
                        in_stock=in_stock
                    )
                else:
                    return ScrapeResult(
                        success=False,
                        product_id=target.id,
                        error_message="Price selector could not identify numerical price value."
                    )

            except Exception as e:
                await browser.close()
                return ScrapeResult(
                    success=False,
                    product_id=target.id,
                    error_message=str(e)
                )
