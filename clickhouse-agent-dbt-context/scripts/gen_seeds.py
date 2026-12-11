"""Generate the synthetic seed data. Everything here is made up."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(20261211)
out = Path(__file__).resolve().parent.parent / "dbt" / "seeds"

segments = ["Enterprise", "Commercial", "SMB"]
countries = ["JP", "US", "DE", "SG"]
customers = []
for i in range(1, 41):
    created = datetime(2026, 1, 1) + timedelta(days=random.randint(0, 240))
    customers.append({
        "customer_id": f"C{i:04d}",
        "company_name": f"Sample Company {i:02d}",
        "segment": random.choices(segments, weights=[2, 3, 5])[0],
        "country": random.choice(countries),
        "created_at": created.strftime("%Y-%m-%d %H:%M:%S"),
        "is_deleted": 1 if i % 13 == 0 else 0,
    })

orders = []
start = datetime(2026, 9, 1)
for i in range(1, 601):
    c = random.choice(customers)
    ordered = start + timedelta(minutes=random.randint(0, 91 * 24 * 60 - 1))
    status = random.choices(["completed", "cancelled", "returned"], weights=[85, 9, 6])[0]
    base = {"Enterprise": 180000, "Commercial": 60000, "SMB": 15000}[c["segment"]]
    orders.append({
        "order_id": f"O{i:05d}",
        "customer_id": c["customer_id"],
        "ordered_at": ordered.strftime("%Y-%m-%d %H:%M:%S"),
        "status": status,
        "amount_jpy": int(base * random.uniform(0.4, 2.2) // 100 * 100),
    })
orders.sort(key=lambda o: o["ordered_at"])

for name, rows in (("raw_customers", customers), ("raw_orders", orders)):
    with open(out / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))
