import re


def _extract_prices(price_text: str) -> list[float]:
    """Extract all numeric values that look like prices from a text."""
    if not price_text:
        return []
    return [
        float(p)
        for p in re.findall(r"[\d,]+\.?\d*", price_text.replace(",", ""))
        if p
    ]


def parse_price(price_text: str) -> float | None:
    """Extract the first numeric price from a string like '$123.45' or 'US $99.00'.

    For range prices (e.g. '$10.00 to $20.00') this returns the lower bound.
    Use `parse_max_price` instead when enforcing a budget — a range item
    should pass the filter only if its highest price fits the budget.

    Returns None if no price can be parsed.
    """
    prices = _extract_prices(price_text)
    return prices[0] if prices else None


def parse_max_price(price_text: str) -> float | None:
    """Extract the highest numeric price from a string.

    For budget enforcement on range prices like '$10 to $300':
    `parse_price` returns 10.00 and would let the item pass a $50 filter
    even though the actual charge could be $300. `parse_max_price` returns
    300.00 so the item is rejected.

    Returns None if no price can be parsed.
    """
    prices = _extract_prices(price_text)
    return max(prices) if prices else None
