"""Small shopping-cart system under test. Intentionally contains a discount bug."""

def total(items: list[float], discount_percent: float = 0) -> float:
    if not 0 <= discount_percent <= 100:
        raise ValueError('discount_percent must be 0..100')
    if any(price < 0 for price in items):
        raise ValueError('prices cannot be negative')
    subtotal = sum(items)
    # Intentional defect for demonstration: percent is applied as a flat amount.
    return round(max(0, subtotal - discount_percent), 2)
