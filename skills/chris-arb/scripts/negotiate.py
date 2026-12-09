"""Offline decision support. Use one currency, period, scope and tax basis per comparison."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import re

LIBRARY = Path(__file__).resolve().parents[1] / "references" / "library.json"


def find(query):
    cards = json.loads(LIBRARY.read_text(encoding="utf-8"))["cards"]
    terms = query.casefold().split()
    return [card for card in cards if all(term in " ".join(
        value.casefold() for value in card.values() if isinstance(value, str)
    ) for term in terms)]


def amount(value):
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", str(value)):
        raise ValueError("Use a nonnegative amount, up to 12 digits and two decimal places")
    return Decimal(str(value))


def evaluate(side, price, alternative, cost, limit, other=None):
    """Alternative is already net. Cost applies only to the current deal."""
    if side not in ("seller", "buyer"):
        raise ValueError("Choose buyer or seller")
    price, alternative, cost, limit = map(amount, (price, alternative, cost, limit))
    seller = side == "seller"
    net = price - cost if seller else price + cost
    margin = net - alternative if seller else alternative - net
    boundary = max(limit, alternative + cost) if seller else min(limit, alternative - cost)
    width = None
    if other is not None:
        other = amount(other)
        width = other - boundary if seller else boundary - other
    return {
        "net": f"{net:.2f}",
        "margin": f"{margin:.2f}",
        "own_boundary": f"{boundary:.2f}",
        "within_own_limit": price >= boundary if seller else price <= boundary,
        "width": None if width is None else f"{width:.2f}",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("find").add_argument("query")
    offer = commands.add_parser("offer")
    offer.add_argument("side", choices=["seller", "buyer"])
    for name in ["price", "alternative", "cost", "limit"]:
        offer.add_argument(name)
    offer.add_argument("--other")
    args = vars(parser.parse_args())
    try:
        result = find(args["query"]) if args.pop("action") == "find" else evaluate(**args)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
