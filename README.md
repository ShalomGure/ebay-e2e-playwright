# eBay E2E Automation — Playwright + Python

End-to-end test automation for eBay: search products by name, filter by price, add to cart, and verify the cart total stays within budget.

## Prerequisites

- Python 3.10+
- pip

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Install Playwright browsers
playwright install chromium

# 3. Configure credentials (optional — test runs as guest without them)
cp .env.example .env
# Edit .env with your eBay username and password
```

## Running Tests

```bash
# Run tests with Allure reporting
pytest tests/ --alluredir=reports/allure-results -v

# View the Allure report (requires Allure CLI installed)
allure serve reports/allure-results
```

### Configuration

Edit `config/test_data.json` to change test parameters:

```json
{
  "base_url": "https://www.ebay.com",
  "search": {
    "query": "shoes",
    "max_price": 220,
    "limit": 5
  },
  "browser": {
    "headless": false,
    "slow_mo": 100
  }
}
```

Set `headless: true` for CI/headless execution.

## Architecture

```
├── pages/                          # Page Object Model (POM)
│   ├── base_page.py                # BasePage — shared methods (navigate, screenshot, wait)
│   ├── login_page.py               # LoginPage — eBay sign-in flow
│   ├── home_page.py                # HomePage — search bar interaction
│   ├── search_results_page.py      # SearchResultsPage — price filter, item collection, paging
│   ├── product_page.py             # ProductPage — variant selection, add to cart
│   └── cart_page.py                # CartPage — read total, verify budget
├── utils/                          # Utility modules
│   ├── config_loader.py            # ConfigLoader — loads JSON config + .env
│   └── price_parser.py             # parse_price() — extracts float from "$123.45"
├── tests/
│   ├── conftest.py                 # Pytest fixtures (browser, page, config)
│   └── test_ebay_e2e.py            # Main E2E test + core functions
├── config/
│   └── test_data.json              # Data-driven test inputs
├── screenshots/                    # Auto-saved screenshots per step
└── reports/                        # Allure report output
```

### Design Patterns

- **Page Object Model (POM):** Each page/screen is a separate class with locators and actions encapsulated. This keeps tests readable and selectors maintainable.
- **OOP Inheritance:** All page objects inherit from `BasePage` which provides `navigate()`, `take_screenshot()`, and `wait_for_element()`.
- **Data-Driven:** Test inputs (search query, price, limit) come from `config/test_data.json`. Credentials come from `.env`. No hardcoded values in test code.
- **Single Responsibility (SRP):** Each class/module has one concern — `ConfigLoader` loads config, `parse_price` parses prices, each page object handles one page.

### Core Functions

| Function | Description |
|----------|-------------|
| `search_items_by_name_under_price(page, query, max_price, limit)` | Searches eBay, applies price filter, collects up to `limit` item URLs with pagination support |
| `add_items_to_cart(page, urls)` | Opens each product URL, selects random variants, clicks "Add to cart", takes screenshots |
| `assert_cart_total_not_exceeds(page, budget_per_item, items_count)` | Opens cart, reads total, asserts total ≤ budget × item count |

## Assumptions & Limitations

- **Login:** If `EBAY_USERNAME` and `EBAY_PASSWORD` are provided in `.env`, the test will attempt a real login. Otherwise, it runs as a guest. No CAPTCHA handling (as specified in the instructions).
- **Currency:** Prices are parsed assuming USD ($) format.
- **Variants:** The test selects random available variants (size/color). If a product has no variants, it skips variant selection.
- **Add to Cart:** Some eBay listings (auctions, "Buy It Now" only) may not have an "Add to Cart" button — these are skipped with a warning.
- **Price Filter:** If eBay's price filter UI is not available on the results page, the test falls back to client-side price checking.
- **Dynamic Selectors:** eBay frequently updates its HTML structure. If selectors break, update the locator constants in the relevant page object class.
