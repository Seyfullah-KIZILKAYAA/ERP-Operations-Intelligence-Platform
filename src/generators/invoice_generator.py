"""Logo-uyumlu fatura verisi üretimi (LG_XXX_INVOICE / STLINE)."""

import random
from datetime import date, timedelta

import numpy as np
import pandas as pd


class InvoiceGenerator:
    def __init__(
        self,
        customers_df: pd.DataFrame,
        items_df: pd.DataFrame,
        seed: int = 42,
        num_records: int = 1500,
        date_start: str = "2023-01-01",
        date_end: str = "2025-12-31",
        anomaly_rate: float = 0.04,
    ):
        random.seed(seed)
        np.random.seed(seed)
        self.customers = customers_df
        self.items = items_df
        self.num_records = num_records
        self.date_start = date.fromisoformat(date_start)
        self.date_end = date.fromisoformat(date_end)
        self.anomaly_rate = anomaly_rate

        self.buyers = customers_df[customers_df["account_type"].isin([0, 2])]
        self.suppliers = customers_df[customers_df["account_type"].isin([1, 2])]

    def _seasonal_date(self) -> date:
        total_days = (self.date_end - self.date_start).days
        d = self.date_start + timedelta(days=random.randint(0, total_days))
        month = d.month
        # Mevsimsel ağırlık: yaz düşük, yıl sonu yüksek
        weights = {1: 0.9, 2: 0.85, 3: 0.95, 4: 1.0, 5: 1.05, 6: 1.1,
                   7: 0.7, 8: 0.65, 9: 1.0, 10: 1.1, 11: 1.15, 12: 1.2}
        if random.random() > weights.get(month, 1.0):
            return self._seasonal_date()
        # Hafta sonu hariç
        if d.weekday() >= 5 and random.random() < 0.9:
            d -= timedelta(days=d.weekday() - 4)
        return d

    def generate(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        invoices = []
        lines = []
        line_id = 1

        for i in range(1, self.num_records + 1):
            is_anomaly = random.random() < self.anomaly_rate

            # TRCODE: 1=Alış, 2=Perakende Satış, 3=Toptan Satış, 5=Satış İade
            tr_type = random.choices([3, 2, 1, 5], weights=[50, 15, 30, 5])[0]
            is_sale = tr_type in (2, 3, 5)
            customer_pool = self.buyers if is_sale else self.suppliers
            customer = customer_pool.sample(1).iloc[0]

            inv_date = self._seasonal_date()
            num_lines = random.choices([1, 2, 3, 4, 5, 8], weights=[15, 30, 25, 15, 10, 5])[0]
            if is_anomaly:
                num_lines = random.randint(10, 25)

            invoice_lines = []
            for j in range(num_lines):
                item = self.items.sample(1).iloc[0]
                qty = round(random.uniform(1, 80), 3)
                price = float(item["avg_cost"]) * random.uniform(0.85, 1.4)

                # Anomali: aşırı fiyat
                if is_anomaly and j == 0:
                    price *= random.uniform(5, 15)

                price = round(price, 4)
                vat_rate = float(item["vat_rate"])
                total = round(qty * price, 2)
                vat_amt = round(total * vat_rate / 100, 2)
                disc_rate = random.choices([0, 3, 5, 10, 15], weights=[60, 15, 10, 10, 5])[0]
                disc_amt = round(total * disc_rate / 100, 2)
                net = round(total - disc_amt + vat_amt, 2)

                line = {
                    "logo_logical_ref": line_id,
                    "invoice_id": i,
                    "line_number": j + 1,
                    "line_type": 0,
                    "item_id": int(item["logo_logical_ref"]),
                    "quantity": qty,
                    "unit_price": price,
                    "total": total,
                    "vat_rate": vat_rate,
                    "vat_amount": vat_amt,
                    "discount_rate": disc_rate,
                    "discount_amount": disc_amt,
                    "net_total": net,
                    "cost_total": round(float(item["avg_cost"]) * qty * 0.7, 2),
                    "source_warehouse": 1,
                    "dest_warehouse": 0,
                    "io_code": 3 if is_sale else 1,
                }
                invoice_lines.append(line)
                lines.append(line)
                line_id += 1

            gross = sum(l["total"] for l in invoice_lines)
            total_vat = sum(l["vat_amount"] for l in invoice_lines)
            total_disc = sum(l["discount_amount"] for l in invoice_lines)
            net_total = sum(l["net_total"] for l in invoice_lines)

            payment_days = random.choice([0, 15, 30, 45, 60])

            invoices.append({
                "logo_logical_ref": i,
                "invoice_number": f"{'SFT' if is_sale else 'AFT'}{inv_date.year % 100}{i:06d}",
                "invoice_date": inv_date,
                "invoice_time": random.randint(28800, 64800),
                "transaction_type": tr_type,
                "customer_id": int(customer["logo_logical_ref"]),
                "source_warehouse": 1,
                "document_number": f"BLG-{i:06d}",
                "gross_total": gross,
                "net_total": net_total,
                "total_vat": total_vat,
                "total_discounts": total_disc,
                "total_expenses": 0,
                "currency_code": 0,
                "exchange_rate": 1.0,
                "payment_term_days": payment_days,
                "due_date": inv_date + timedelta(days=payment_days),
                "is_cancelled": False,
                "is_dispatched": random.random() > 0.1,
                "notes": None,
            })

        return pd.DataFrame(invoices), pd.DataFrame(lines)
