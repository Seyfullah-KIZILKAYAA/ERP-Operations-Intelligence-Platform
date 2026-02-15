"""Logo-uyumlu stok hareketi verisi üretimi (LG_XXX_STLINE)."""

import random

import pandas as pd


class StockMoveGenerator:
    def __init__(
        self,
        invoice_lines_df: pd.DataFrame,
        invoices_df: pd.DataFrame,
        dispatches_df: pd.DataFrame,
        seed: int = 42,
    ):
        random.seed(seed)
        self.invoice_lines = invoice_lines_df
        self.invoices = invoices_df
        self.dispatches = dispatches_df

    def generate(self) -> pd.DataFrame:
        """Fatura satırlarından stok hareketi üret."""
        records = []

        # Invoice → dispatch eşleşmesi
        inv_dispatch_map = {}
        for _, d in self.dispatches.iterrows():
            inv_dispatch_map[int(d["invoice_id"])] = int(d["logo_logical_ref"])

        inv_map = {}
        for _, inv in self.invoices.iterrows():
            inv_map[int(inv["logo_logical_ref"])] = inv

        for idx, (_, line) in enumerate(self.invoice_lines.iterrows(), 1):
            inv_id = int(line["invoice_id"])
            inv = inv_map.get(inv_id)
            if inv is None:
                continue

            records.append({
                "logo_logical_ref": idx,
                "dispatch_id": inv_dispatch_map.get(inv_id),
                "invoice_id": inv_id,
                "item_id": int(line["item_id"]),
                "transaction_date": inv["invoice_date"],
                "transaction_type": int(inv["transaction_type"]),
                "line_type": int(line["line_type"]),
                "io_code": int(line["io_code"]),
                "quantity": float(line["quantity"]),
                "unit_price": float(line["unit_price"]),
                "total": float(line["total"]),
                "source_warehouse": 1,
                "dest_warehouse": 0,
                "customer_id": int(inv["customer_id"]),
            })

        return pd.DataFrame(records)
