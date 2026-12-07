"""A safe, predefined test catalog. No model-generated code is executed."""
from dataclasses import dataclass
from sample_app.cart import total

@dataclass(frozen=True)
class Case:
    id: str
    description: str
    expected: object
    prices: tuple[float, ...]
    discount: float = 0
    error: type[Exception] | None = None

CATALOG = {
    'empty': Case('empty', 'Empty cart is zero', 0.0, ()),
    'sum': Case('sum', 'Multiple item prices add correctly', 30.0, (10, 20)),
    'discount': Case('discount', '10% off $100 equals $90', 90.0, (40, 60), 10),
    'full_discount': Case('full_discount', '100% discount yields zero', 0.0, (30,), 100),
    'invalid_discount': Case('invalid_discount', 'Discount over 100 is rejected', None, (10,), 101, ValueError),
    'negative_price': Case('negative_price', 'Negative item price is rejected', None, (-1,), 0, ValueError),
}

def execute_case(case_id: str) -> dict:
    case = CATALOG[case_id]
    try:
        actual = total(list(case.prices), case.discount)
        passed = case.error is None and actual == case.expected
        observed = actual
    except Exception as exc:
        passed = case.error is not None and isinstance(exc, case.error)
        observed = f'{type(exc).__name__}: {exc}'
    return {'id': case.id, 'description': case.description,
            'expected': case.error.__name__ if case.error else case.expected,
            'observed': observed, 'passed': passed}
