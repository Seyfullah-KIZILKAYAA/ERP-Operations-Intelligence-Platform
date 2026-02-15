"""Veri temizleme ve zenginleştirme (Transform aşaması)."""

import logging

import pandas as pd

logger = logging.getLogger(__name__)


class Transformer:
    """7 adımlı veri temizleme + türetilmiş alanlar."""

    def _base_clean(self, df: pd.DataFrame, name: str) -> pd.DataFrame:
        """Tüm tablolara uygulanan temel temizlik."""
        before = len(df)

        # 1. Duplicate kaldır
        df = df.drop_duplicates()

        # 2. Tamamen boş satırları kaldır
        df = df.dropna(how="all")

        # 3. String sütunları temizle
        str_cols = df.select_dtypes(include="object").columns
        for col in str_cols:
            df[col] = df[col].str.strip() if df[col].dtype == "object" else df[col]

        after = len(df)
        if before != after:
            logger.info("  %s: %d → %d kayıt (temizlendi)", name, before, after)

        return df

    def transform_customers(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._base_clean(df, "customers")
        # Boş email'leri None yap
        if "email" in df.columns:
            df["email"] = df["email"].replace("", None)
        return df

    def transform_items(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._base_clean(df, "items")
        # Negatif stok seviyeleri düzelt
        for col in ["min_stock_level", "max_stock_level", "avg_cost"]:
            if col in df.columns:
                df[col] = df[col].clip(lower=0)
        return df

    def transform_orders(self, orders: pd.DataFrame, lines: pd.DataFrame):
        orders = self._base_clean(orders, "orders")
        lines = self._base_clean(lines, "order_lines")

        # Tarih dönüşümü
        if "order_date" in orders.columns:
            orders["order_date"] = pd.to_datetime(orders["order_date"])

        # Negatif tutarları kaldır
        if "net_total" in lines.columns:
            lines = lines[lines["net_total"] >= 0]

        return orders, lines

    def transform_invoices(self, invoices: pd.DataFrame, lines: pd.DataFrame):
        invoices = self._base_clean(invoices, "invoices")
        lines = self._base_clean(lines, "invoice_lines")

        # Tarih dönüşümü
        if "invoice_date" in invoices.columns:
            invoices["invoice_date"] = pd.to_datetime(invoices["invoice_date"])

        # Türetilmiş alanlar (ML için)
        invoices["year"] = invoices["invoice_date"].dt.year
        invoices["month"] = invoices["invoice_date"].dt.month
        invoices["quarter"] = invoices["invoice_date"].dt.quarter
        invoices["day_of_week"] = invoices["invoice_date"].dt.dayofweek
        invoices["is_weekend"] = invoices["day_of_week"].isin([5, 6])

        # İşlem yönü
        invoices["direction"] = invoices["transaction_type"].map({
            1: "purchase", 2: "sale", 3: "sale",
            4: "purchase_return", 5: "sale_return",
        })

        # Saat hesaplama (invoice_time saniye cinsindendir)
        if "invoice_time" in invoices.columns:
            invoices["hour_of_day"] = invoices["invoice_time"] // 3600

        return invoices, lines

    def transform_dispatches(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._base_clean(df, "dispatches")
        if "dispatch_date" in df.columns:
            df["dispatch_date"] = pd.to_datetime(df["dispatch_date"])
        return df

    def transform_stock_movements(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._base_clean(df, "stock_movements")
        if "transaction_date" in df.columns:
            df["transaction_date"] = pd.to_datetime(df["transaction_date"])
        return df

    def transform_customer_transactions(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._base_clean(df, "customer_transactions")
        if "transaction_date" in df.columns:
            df["transaction_date"] = pd.to_datetime(df["transaction_date"])
        return df

    def transform_cash_transactions(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._base_clean(df, "cash_transactions")
        if "transaction_date" in df.columns:
            df["transaction_date"] = pd.to_datetime(df["transaction_date"])
        return df

    def transform_bank_transactions(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._base_clean(df, "bank_transactions")
        if "transaction_date" in df.columns:
            df["transaction_date"] = pd.to_datetime(df["transaction_date"])
        return df
