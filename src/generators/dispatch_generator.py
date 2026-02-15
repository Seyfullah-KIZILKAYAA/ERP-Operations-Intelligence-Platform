"""Logo-uyumlu irsaliye/stok fişi verisi üretimi (LG_XXX_STFICHE)."""

import random
from datetime import timedelta

import pandas as pd


class DispatchGenerator:
    def __init__(self, invoices_df: pd.DataFrame, seed: int = 42):
        random.seed(seed)
        self.invoices = invoices_df

    def generate(self) -> pd.DataFrame:
        """Faturalandırılmış kayıtlardan irsaliye üret."""
        dispatched = self.invoices[self.invoices["is_dispatched"] == True].copy()
        records = []

        for idx, (_, inv) in enumerate(dispatched.iterrows(), 1):
            inv_type = int(inv["transaction_type"])

            # Fatura tipine göre irsaliye tipi
            dispatch_tr = {1: 1, 2: 2, 3: 3, 5: 7}.get(inv_type, 3)
            io_code = 3 if inv_type in (2, 3, 5) else 1

            dispatch_date = pd.to_datetime(inv["invoice_date"]) - timedelta(
                days=random.randint(0, 3)
            )

            records.append({
                "logo_logical_ref": idx,
                "dispatch_number": f"IRS{idx:08d}",
                "dispatch_date": dispatch_date.date(),
                "transaction_type": dispatch_tr,
                "customer_id": int(inv["customer_id"]),
                "source_warehouse": 1,
                "dest_warehouse": 0,
                "io_code": io_code,
                "gross_total": float(inv["gross_total"]),
                "net_total": float(inv["net_total"]),
                "total_vat": float(inv["total_vat"]),
                "invoice_id": int(inv["logo_logical_ref"]),
                "is_cancelled": False,
                "is_invoiced": True,
                "notes": None,
            })

        return pd.DataFrame(records)
