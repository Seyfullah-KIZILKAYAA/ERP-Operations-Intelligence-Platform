"""PostgreSQL'e veri yükleme (Load aşaması)."""

import logging

import pandas as pd
from sqlalchemy import create_engine

logger = logging.getLogger(__name__)

TABLE_MAP = {
    "customers": "erp_customers",
    "items": "erp_items",
    "orders": "erp_orders",
    "order_lines": "erp_order_lines",
    "invoices": "erp_invoices",
    "invoice_lines": "erp_invoice_lines",
    "dispatches": "erp_dispatches",
    "stock_movements": "erp_stock_movements",
    "customer_transactions": "erp_customer_transactions",
    "cash_transactions": "erp_cash_transactions",
    "bank_transactions": "erp_bank_transactions",
}

# ETL transform aşamasında eklenen türetilmiş sütunlar — DB'ye yüklenmez
DERIVED_COLUMNS = {
    "invoices": ["year", "month", "quarter", "day_of_week", "is_weekend", "direction", "hour_of_day"],
}


class Loader:
    def __init__(self, database_url: str):
        self.engine = create_engine(database_url)

    def _load(self, df: pd.DataFrame, table_key: str, if_exists: str = "replace") -> int:
        """DataFrame'i PostgreSQL tablosuna yükle."""
        db_table = TABLE_MAP[table_key]

        # Türetilmiş sütunları kaldır
        drop_cols = DERIVED_COLUMNS.get(table_key, [])
        df = df.drop(columns=[c for c in drop_cols if c in df.columns], errors="ignore")

        # logo_logical_ref sütununu kaldır (DB auto-increment)
        if "logo_logical_ref" in df.columns:
            df = df.drop(columns=["logo_logical_ref"])

        df.to_sql(
            name=db_table,
            con=self.engine,
            if_exists=if_exists,
            index=False,
            chunksize=500,
            method="multi",
        )
        logger.info("  %s: %d kayıt yüklendi (%s)", db_table, len(df), if_exists)
        return len(df)

    def load_customers(self, df: pd.DataFrame) -> int:
        return self._load(df, "customers")

    def load_items(self, df: pd.DataFrame) -> int:
        return self._load(df, "items")

    def load_orders(self, orders: pd.DataFrame, lines: pd.DataFrame) -> int:
        n1 = self._load(orders, "orders")
        n2 = self._load(lines, "order_lines")
        return n1 + n2

    def load_invoices(self, invoices: pd.DataFrame, lines: pd.DataFrame) -> int:
        n1 = self._load(invoices, "invoices")
        n2 = self._load(lines, "invoice_lines")
        return n1 + n2

    def load_dispatches(self, df: pd.DataFrame) -> int:
        return self._load(df, "dispatches")

    def load_stock_movements(self, df: pd.DataFrame) -> int:
        return self._load(df, "stock_movements")

    def load_customer_transactions(self, df: pd.DataFrame) -> int:
        return self._load(df, "customer_transactions")

    def load_cash_transactions(self, df: pd.DataFrame) -> int:
        return self._load(df, "cash_transactions")

    def load_bank_transactions(self, df: pd.DataFrame) -> int:
        return self._load(df, "bank_transactions")
