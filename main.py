import json
import asyncio
import argparse
from pathlib import Path
from typing import List
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from src.config import Config
from src.models import ProductTarget, PriceRecord, AlertEvent
from src.scraper import ScraperEngine
from src.storage import StorageManager
from src.notifier import Notifier
from src.cli import console, print_banner, display_summary_table

def load_products() -> List[ProductTarget]:
    if not Config.PRODUCTS_FILE.exists():
        return []
    with open(Config.PRODUCTS_FILE, "r") as f:
        data = json.load(f)
        return [ProductTarget(**item) for item in data]

async def run_tracker():
    print_banner()
    products = load_products()
    if not products:
        console.print("[yellow]No products configured in products.json. Add targets to start monitoring.[/yellow]")
        return

    storage = StorageManager()
    scraper = ScraperEngine()
    notifier = Notifier()

    console.print(f"[bold cyan]Scanning {len(products)} target products...[/bold cyan]\n")

    with Progress(
        SpinnerColumn(spinner_name="dots"),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:
        task = progress.add_task("Monitoring deals...", total=len(products))

        for target in products:
            progress.update(task, description=f"Scraping: [bold white]{target.name[:30]}[/bold white]...")
            res = await scraper.scrape_product(target)
            
            if res.success and res.price is not None:
                old_price = storage.get_latest_price(target.id)
                discount_pct = 0.0
                if old_price and old_price > res.price:
                    discount_pct = ((old_price - res.price) / old_price) * 100.0

                record = PriceRecord(
                    product_id=target.id,
                    product_name=res.title or target.name,
                    url=target.url,
                    current_price=res.price,
                    original_price=old_price or res.price,
                    currency=res.currency,
                    in_stock=res.in_stock,
                    discount_percentage=discount_pct
                )
                storage.save_record(record)

                console.print(f"  [green]✓[/green] {target.name[:35]} → [bold green]${res.price:.2f}[/bold green]")

                # Check Alert Condition
                if res.price <= target.target_price:
                    console.print(f"  [bold magenta]🚨 ALERT TRIGGERED:[/bold magenta] Price ${res.price:.2f} <= Target ${target.target_price:.2f}")
                    alert = AlertEvent(
                        product_id=target.id,
                        product_name=target.name,
                        url=target.url,
                        old_price=old_price,
                        new_price=res.price,
                        target_price=target.target_price,
                        discount_pct=discount_pct
                    )
                    await notifier.send_alert(alert)
            else:
                console.print(f"  [red]✗[/red] {target.name[:35]} → [dim red]{res.error_message}[/dim red]")

            progress.advance(task)

    console.print("\n[bold cyan]Scan complete! Summary table:[/bold cyan]")
    display_summary_table(storage.get_product_summary())

def main():
    parser = argparse.ArgumentParser(description="DealRadar - Automated E-Commerce & Price Intelligence Engine")
    parser.add_argument("--scan", action="store_true", help="Execute an immediate price scan across all targets")
    parser.add_argument("--summary", action="store_true", help="Display latest price status summary table")
    parser.add_argument("--export-csv", action="store_true", help="Export full historical price logs to CSV")
    parser.add_argument("--export-excel", action="store_true", help="Export full historical price logs to Excel (.xlsx)")
    parser.add_argument("--test-alert", action="store_true", help="Send a test notification to configured Discord/Telegram webhooks")
    
    args = parser.parse_args()
    storage = StorageManager()

    if args.test_alert:
        print_banner()
        notifier = Notifier()
        test_event = AlertEvent(
            product_id="test-demo",
            product_name="Sony WH-1000XM5 Premium Noise Canceling Headphones",
            url="https://www.amazon.com/dp/B09XS7JWHH",
            old_price=399.99,
            new_price=278.00,
            target_price=299.99,
            discount_pct=30.5
        )
        console.print("[cyan]Dispatching test alert notification...[/cyan]")
        sent = asyncio.run(notifier.send_alert(test_event))
        if sent:
            console.print("[bold green]✓ Test alert successfully delivered![/bold green]")
        else:
            console.print("[bold yellow]⚠ No alert sent. Ensure DISCORD_WEBHOOK_URL or TELEGRAM credentials are set in .env[/bold yellow]")
    elif args.summary:
        print_banner()
        display_summary_table(storage.get_product_summary())
    elif args.export_csv:
        path = storage.export_to_csv()
        console.print(f"[green]✓ Data exported to CSV successfully:[/green] [bold]{path}[/bold]")
    elif args.export_excel:
        path = storage.export_to_excel()
        console.print(f"[green]✓ Data exported to Excel successfully:[/green] [bold]{path}[/bold]")
    else:
        asyncio.run(run_tracker())

if __name__ == "__main__":
    main()

