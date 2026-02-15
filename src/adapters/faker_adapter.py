"""Faker tabanlı veri kaynağı adaptörü — Logo-uyumlu test verisi üretir."""

from datetime import date
from typing import Optional

import pandas as pd

from config.settings import Settings
from src.adapters.base import ErpDataSource
from src.generators.seed_orchestrator import SeedOrchestrator


class FakerDataSource(ErpDataSource):
    """Faker generator'ları ErpDataSource arayüzüne saran adaptör.

    Tüm veriyi bir kez üretir ve bellekte tutar.
    ETL pipeline bu adaptörü Logo adaptörüyle aynı şekilde kullanır.
    """

    def __init__(self, settings: Settings = None):
        self.settings = settings or Settings()
        self._data: Optional[dict[str, pd.DataFrame]] = None

    def _ensure_data(self) -> None:
        """Veri henüz üretilmediyse üret (lazy initialization)."""
        if self._data is None:
            orchestrator = SeedOrchestrator(self.settings)
            self._data = orchestrator.generate_all()

    def _filter_dates(self, df: pd.DataFrame, date_col: str,
                      start_date: Optional[date], end_date: Optional[date]) -> pd.DataFrame:
        """Tarih aralığı filtresi uygula."""
        if start_date:
            df = df[pd.to_datetime(df[date_col]).dt.date >= start_date]
        if end_date:
            df = df[pd.to_datetime(df[date_col]).dt.date <= end_date]
        return df

    def get_customers(self, active_only: bool = True) -> pd.DataFrame:
        self._ensure_data()
        df = self._data["customers"].copy()
        if active_only:
            df = df[df["is_active"] == True]
        return df

    def get_items(self, active_only: bool = True) -> pd.DataFrame:
        self._ensure_data()
        df = self._data["items"].copy()
        if active_only:
            df = df[df["is_active"] == True]
        return df

    def get_orders(self, start_date=None, end_date=None, transaction_type=None):
        self._ensure_data()
        orders = self._data["orders"].copy()
        lines = self._data["order_lines"].copy()
        orders = self._filter_dates(orders, "order_date", start_date, end_date)
        if transaction_type is not None:
            orders = orders[orders["transaction_type"] == transaction_type]
        order_ids = set(orders["logo_logical_ref"])
        lines = lines[lines["order_id"].isin(order_ids)]
        return orders, lines

    def get_invoices(self, start_date=None, end_date=None, transaction_type=None):
        self._ensure_data()
        invoices = self._data["invoices"].copy()
        lines = self._data["invoice_lines"].copy()
        invoices = self._filter_dates(invoices, "invoice_date", start_date, end_date)
        if transaction_type is not None:
            invoices = invoices[invoices["transaction_type"] == transaction_type]
        inv_ids = set(invoices["logo_logical_ref"])
        lines = lines[lines["invoice_id"].isin(inv_ids)]
        return invoices, lines

    def get_dispatches(self, start_date=None, end_date=None):
        self._ensure_data()
        df = self._data["dispatches"].copy()
        return self._filter_dates(df, "dispatch_date", start_date, end_date)

    def get_stock_movements(self, start_date=None, end_date=None, item_id=None):
        self._ensure_data()
        df = self._data["stock_movements"].copy()
        df = self._filter_dates(df, "transaction_date", start_date, end_date)
        if item_id is not None:
            df = df[df["item_id"] == item_id]
        return df

    def get_customer_transactions(self, customer_id=None, start_date=None, end_date=None):
        self._ensure_data()
        df = self._data["customer_transactions"].copy()
        df = self._filter_dates(df, "transaction_date", start_date, end_date)
        if customer_id is not None:
            df = df[df["customer_id"] == customer_id]
        return df

    def get_cash_transactions(self, start_date=None, end_date=None):
        self._ensure_data()
        df = self._data["cash_transactions"].copy()
        return self._filter_dates(df, "transaction_date", start_date, end_date)

    def get_bank_transactions(self, start_date=None, end_date=None):
        self._ensure_data()
        df = self._data["bank_transactions"].copy()
        return self._filter_dates(df, "transaction_date", start_date, end_date)

    def test_connection(self) -> bool:
        return True
