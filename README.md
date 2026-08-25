# ⚡ DealRadar — Automated E-Commerce & Price Intelligence Engine

[![DealRadar Cloud Engine](https://github.com/arandomguyalive/DealRadar/actions/workflows/tracker.yml/badge.svg)](https://github.com/arandomguyalive/DealRadar/actions/workflows/tracker.yml)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Engine-Playwright%20Async-brightgreen.svg)](https://playwright.dev/)
[![Storage](https://img.shields.io/badge/Storage-SQLite%20%7C%20Pandas%20%7C%20Excel-orange.svg)](https://pandas.pydata.org/)
[![Alerts](https://img.shields.io/badge/Alerts-Discord%20%7C%20Telegram-00F5FF.svg)](https://discord.com/)
[![Cloud](https://img.shields.io/badge/Cloud%20Automation-GitHub%20Actions-purple.svg)](https://github.com/features/actions)

**DealRadar** is an enterprise-grade asynchronous web automation and price intelligence engine built with **Python 3**, **Playwright**, and **Rich**. It dynamically scrapes modern single-page applications (SPAs), tracks historical price trends, calculates discounts against all-time lows, and automatically dispatches rich webhook alerts to **Discord** and **Telegram** when target price thresholds are reached.

---

## 🎯 Key Features

- 🌐 **Dynamic JavaScript Scraping**: Uses Playwright's headless browser engine with full DOM evaluation to extract dynamic prices from React, Vue, and Angular e-commerce platforms.
- ☁️ **24/7 Cloud Automation**: Built-in **GitHub Actions CI/CD pipeline** running autonomous price scans every 6 hours with zero local infrastructure required.
- 🛡️ **Stealth Anti-Detection**: Emulates realistic browser viewports, injects randomized human delay jitter, overrides `navigator.webdriver`, and rotates User-Agent strings.
- 🗄️ **Persistent SQLite History**: Automatically records price snapshots, stock availability, and timestamps across every scrape run.
- 🚨 **Instant Multi-Channel Alerts**: Generates formatted rich embeds for Discord webhooks and Markdown alerts for Telegram bots with one-click store links.
- 📊 **Automated Export Pipelines**: One-command data export directly to **Microsoft Excel (`.xlsx`)** and **CSV** uploaded automatically as downloadable cloud artifacts.
- 💻 **Terminal Dashboard**: Beautiful interactive CLI tables and progress indicators powered by `Rich`.

---

## 🏗️ Architecture Overview

```
[ Target Product URLs ]
         │
         ▼
[ Playwright Browser Engine ] ──► (Anti-Bot Emulation & DOM Evaluation)
         │
         ▼
[ Pydantic Data Extraction ]
         │
         ├───────────────────────────────┐
         ▼                               ▼
[ SQLite Storage & Historical Log ]   [ Alert Evaluation Engine ]
         │                               │ (Price <= Target Threshold)
         ▼                               ▼
[ CSV / Excel Export Pipeline ]      [ Discord & Telegram Webhook Dispatcher ]
         │
         ▼
[ Cloud Artifacts on GitHub ]
```

---

## 🚀 Quickstart & Local Installation

### 1. Clone & Set Up Virtual Environment (via `uv`)
```bash
git clone https://github.com/arandomguyalive/DealRadar.git
cd DealRadar

# Install dependencies using uv (Recommended)
uv sync
uv run playwright install chromium
```

### 2. Configure Alerts & Target Products
Copy the example environment configuration:
```bash
cp .env.example .env
```
Add your Discord Webhook URL or Telegram Bot token to `.env`:
```ini
DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
```

Edit `products.json` to define target items to monitor:
```json
[
  {
    "id": "prod-001",
    "name": "Sony WH-1000XM5 Wireless Headphones",
    "url": "https://example-store.com/product/sony-xm5",
    "target_price": 299.99,
    "currency": "USD"
  }
]
```

---

## 💻 CLI Usage

### Run an Immediate Price Scan:
```bash
uv run python main.py
```

### Test Webhook Alerts:
```bash
uv run python main.py --test-alert
```

### View Current Price Summary Table:
```bash
uv run python main.py --summary
```

### Export Historical Data to Excel / CSV:
```bash
uv run python main.py --export-excel
uv run python main.py --export-csv
```

---

## ☁️ 24/7 Cloud Execution via GitHub Actions

This repository includes a production-ready GitHub Actions workflow that executes autonomous price scans in the cloud:

1. Runs automatically on a **6-hour cron schedule**.
2. Scrapes all target URLs inside Ubuntu cloud runners.
3. Automatically dispatches Discord / Telegram notifications if you configure **GitHub Repository Secrets** (`DISCORD_WEBHOOK_URL` / `TELEGRAM_BOT_TOKEN`).
4. Generates and uploads fresh **Excel (`.xlsx`)** and **CSV** reports available for download in the **Actions** tab.

---

## 💼 Freelance & Client Use Cases

This project demonstrates core skills in high demand by enterprise and e-commerce clients on **Upwork** and **Contra**:

1. **Competitor Price Intelligence**: Automating daily competitor price tracking and inventory alerts for Shopify & Amazon sellers.
2. **Lead Generation & Data Pipelines**: Scraping dynamic directories, cleaning structured data, and exporting formatted spreadsheets.
3. **Automated Discord / Telegram Alert Bots**: Real-time notifications for sneaker drops, ticket sales, liquidation deals, and cryptocurrency price thresholds.

---

## 📄 License
MIT License. Created for portfolio and professional automation use.
