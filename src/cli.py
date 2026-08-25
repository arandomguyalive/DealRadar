from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from typing import List, Dict, Any

console = Console()

def print_banner():
    banner_text = Text()
    banner_text.append("⚡ DEAL RADAR ⚡\n", style="bold cyan")
    banner_text.append("Automated High-Speed E-Commerce & Price Intelligence Engine", style="dim white")
    console.print(Panel(banner_text, border_style="cyan", expand=False))

def display_summary_table(records: List[Dict[str, Any]]):
    if not records:
        console.print("[yellow]No price history records found in database.[/yellow]")
        return

    table = Table(title="📊 Monitored Products & Current Price Status", border_style="cyan")
    table.add_column("ID", style="dim cyan", no_wrap=True)
    table.add_column("Product Name", style="bold white")
    table.add_column("Latest Price", justify="right", style="bold green")
    table.add_column("Discount", justify="right", style="magenta")
    table.add_column("In Stock", justify="center")
    table.add_column("Last Scraped", style="dim")

    for r in records:
        stock_status = "✅ In Stock" if r.get("in_stock") else "❌ Out of Stock"
        discount = f"-{r.get('discount_percentage', 0):.1f}%" if r.get("discount_percentage") else "0.0%"
        price_str = f"${r.get('latest_price', 0):.2f}"
        
        table.add_row(
            str(r.get("product_id")),
            str(r.get("product_name"))[:45] + "..." if len(str(r.get("product_name"))) > 45 else str(r.get("product_name")),
            price_str,
            discount,
            stock_status,
            str(r.get("last_scraped", ""))[:19]
        )

    console.print(table)
