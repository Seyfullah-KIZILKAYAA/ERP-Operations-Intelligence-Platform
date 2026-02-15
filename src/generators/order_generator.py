"""Logo-uyumlu sipariş fişi verisi üretimi (LG_XXX_ORFICHE / ORFLINE)."""

import random
from datetime import date, timedelta

import numpy as np
import pandas as pd


class OrderGenerator:
    def __init__(
        self,
        customers_df: pd.DataFrame,
        items_df: pd.DataFrame,
        seed: int = 42,
        num_records: int = 2000,
        date_start: str = "2023-01-01",
        date_end: str = "2025-12-31",
    ):
        random.seed(seed)
        np.random.seed(seed)
        self.customers = customers_df
        self.items = items_df
        self.num_records = num_records
        self.date_start = date.fromisoformat(date_start)
        self.date_end = date.fromisoformat(date_end)

        self.buyers = customers_df[customers_df["account_type"].isin([0, 2])]
        self.suppliers = customers_df[customers_df["account_type"].isin([1, 2])]

    def _seasonal_date(self) -> date:
        """Türk iş takvimine uygun mevsimsel tarih üret."""
        total_days = (self.date_end - self.date_start).days
        d = self.date_start + timedelta(days=random.randint(0, total_days))
        # Hafta sonu hariç tut (%85 ihtimalle)
        if d.weekday() >= 5 and random.random() < 0.85:
            d -= timedelta(days=d.weekday() - 4)
        return d

    def generate(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        orders = []
        lines = []
        line_id = 1

        for i in range(1, self.num_records + 1):
            # %70 satış, %30 alış
            tr_type = random.choices([2, 1], weights=[70, 30])[0]
            is_sale = tr_type == 2
            customer_pool = self.buyers if is_sale else self.suppliers
            customer = customer_pool.sample(1).iloc[0]

            ord_date = self._seasonal_date()
            num_lines = random.choices([1, 2, 3, 4, 5], weights=[20, 35, 25, 12, 8])[0]

            order_lines = []
            for j in range(num_lines):
                item = self.items.sample(1).iloc[0]
                qty = round(random.uniform(1, 50), 3)
                price = float(item["avg_cost"]) * random.uniform(0.9, 1.3)
                price = round(price, 4)
                vat_rate = float(item["vat_rate"])
                total = round(qty * price, 2)
                vat_amt = round(total * vat_rate / 100, 2)
                net = round(total + vat_amt, 2)

                order_lines.append({
                    "logo_logical_ref": line_id,
                    "order_id": i,
                    "line_number": j + 1,
                    "item_id": int(item["logo_logical_ref"]),
                    "quantity": qty,
                    "unit_price": price,
                    "total": total,
                    "vat_rate": vat_rate,
                    "vat_amount": vat_amt,
                    "discount_rate": 0,
                    "discount_amount": 0,
                    "net_total": net,
                    "is_closed": random.random() > 0.3,
                    "shipped_quantity": qty if random.random() > 0.2 else 0,
                })
                lines.append(order_lines[-1])
                line_id += 1

            gross = sum(l["total"] for l in order_lines)
            total_vat = sum(l["vat_amount"] for l in order_lines)
            net_total = sum(l["net_total"] for l in order_lines)

            orders.append({
                "logo_logical_ref": i,
                "order_number": f"{'SSP' if is_sale else 'ASP'}{ord_date.year % 100}{i:06d}",
                "order_date": ord_date,
                "order_time": random.randint(28800, 64800),
                "transaction_type": tr_type,
                "customer_id": int(customer["logo_logical_ref"]),
                "source_warehouse": 1,
                "dest_warehouse": 0,
                "notes": None,
                "gross_total": gross,
                "net_total": net_total,
                "total_vat": total_vat,
                "total_discounts": 0,
                "currency_code": 0,
                "exchange_rate": 1.0,
                "status": random.choices([0, 1, 2], weights=[10, 30, 60])[0],
                "is_cancelled": random.random() < 0.02,
            })

        return pd.DataFrame(orders), pd.DataFrame(lines)
