import os, json
from dotenv import load_dotenv
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import OrderArgs, OrderType
from py_clob_client.order_builder.constants import BUY, SELL

load_dotenv()

# Config
HOST = "https://clob.polymarket.com"
CHAIN_ID = 137  # Polygon mainnet
KEY = os.getenv("PRIVATE_KEY")

client = ClobClient(HOST, key=KEY, chain_id=CHAIN_ID)

# Derive API creds from wallet
client.set_api_creds(client.create_or_derive_api_creds())


def get_markets(query="", limit=5):
    """Search markets."""
    markets = client.get_markets(next_cursor="MA==")
    results = []
    for m in markets.get("data", []):
        if query.lower() in m.get("question", "").lower():
            results.append(m)
            if len(results) >= limit:
                break
    return results


def get_market_price(token_id):
    """Get current best bid/ask."""
    book = client.get_order_book(token_id)
    bids = book.bids or []
    asks = book.asks or []
    best_bid = float(bids[0].price) if bids else 0
    best_ask = float(asks[0].price) if asks else 1
    return {"bid": best_bid, "ask": best_ask}


def buy(token_id, amount, price):
    """Place a limit buy order."""
    order_args = OrderArgs(
        price=price,
        size=amount,
        side=BUY,
        token_id=token_id,
    )
    signed = client.create_order(order_args)
    return client.post_order(signed, OrderType.GTC)


def sell(token_id, amount, price):
    """Place a limit sell order."""
    order_args = OrderArgs(
        price=price,
        size=amount,
        side=SELL,
        token_id=token_id,
    )
    signed = client.create_order(order_args)
    return client.post_order(signed, OrderType.GTC)


def cancel_all():
    """Cancel all open orders."""
    return client.cancel_all()


def show_positions():
    """Show open orders."""
    return client.get_orders()


# --- Simple CLI ---
if __name__ == "__main__":
    print("Polymarket Bot Ready")
    print("Commands: search, price, buy, sell, orders, cancel, quit")

    while True:
        cmd = input("\n> ").strip().lower()

        if cmd == "quit":
            break

        elif cmd == "search":
            q = input("Query: ")
            for m in get_markets(q):
                tokens = m.get("tokens", [])
                print(f"\n{m['question']}")
                for t in tokens:
                    print(f"  {t['outcome']}: token_id={t['token_id']}")

        elif cmd == "price":
            tid = input("Token ID: ").strip()
            p = get_market_price(tid)
            print(f"Bid: {p['bid']:.2f} | Ask: {p['ask']:.2f}")

        elif cmd == "buy":
            tid = input("Token ID: ").strip()
            amt = float(input("Amount (USDC): "))
            price = float(input("Price (0-1): "))
            print(buy(tid, amt, price))

        elif cmd == "sell":
            tid = input("Token ID: ").strip()
            amt = float(input("Amount: "))
            price = float(input("Price (0-1): "))
            print(sell(tid, amt, price))

        elif cmd == "orders":
            print(json.dumps(show_positions(), indent=2))

        elif cmd == "cancel":
            print(cancel_all())

        else:
            print("Unknown command")
