"""Adaptörden veri çıkarma (Extract aşaması)."""

import logging
from datetime import date
from typing import Optional

import pandas as pd

from src.adapters.base import ErpDataSource

logger = logging.getLogger(__name__)


class Extractor:
    def __init__(self, data_source: ErpDataSource):
        self.source = data_source

    def extract_customers(self) -> pd.DataFrame:
        logger.info("Müşteriler çıkarılıyor...")
        df = self.source.get_customers(active_only=False)
        logger.info("  → %d müşteri çıkarıldı", len(df))
        return df

    def extract_items(self) -> pd.DataFrame:
        logger.info("Ürünler çıkarılıyor...")
        df = self.source.get_items(active_only=False)
        logger.info("  → %d ürün çıkarıldı", len(df))
        return df

    def extract_orders(self, start_date: Optional[date] = None, end_date: Optional[date] = None):
        logger.info("Siparişler çıkarılıyor...")
        orders, lines = self.source.get_orders(start_date=start_date, end_date=end_date)
        logger.info("  → %d sipariş, %d satır çıkarıldı", len(orders), len(lines))
        return orders, lines

    def extract_invoices(self, start_date: Optional[date] = None, end_date: Optional[date] = None):
        logger.info("Faturalar çıkarılıyor...")
        invoices, lines = self.source.get_invoices(start_date=start_date, end_date=end_date)
        logger.info("  → %d fatura, %d satır çıkarıldı", len(invoices), len(lines))
        return invoices, lines

    def extract_dispatches(self, start_date: Optional[date] = None, end_date: Optional[date] = None):
        logger.info("İrsaliyeler çıkarılıyor...")
        df = self.source.get_dispatches(start_date=start_date, end_date=end_date)
        logger.info("  → %d irsaliye çıkarıldı", len(df))
        return df

    def extract_stock_movements(self, start_date: Optional[date] = None, end_date: Optional[date] = None):
        logger.info("Stok hareketleri çıkarılıyor...")
        df = self.source.get_stock_movements(start_date=start_date, end_date=end_date)
        logger.info("  → %d stok hareketi çıkarıldı", len(df))
        return df

    def extract_customer_transactions(self, start_date: Optional[date] = None, end_date: Optional[date] = None):
        logger.info("Cari hesap hareketleri çıkarılıyor...")
        df = self.source.get_customer_transactions(start_date=start_date, end_date=end_date)
        logger.info("  → %d cari hareket çıkarıldı", len(df))
        return df

    def extract_cash_transactions(self, start_date: Optional[date] = None, end_date: Optional[date] = None):
        logger.info("Kasa işlemleri çıkarılıyor...")
        df = self.source.get_cash_transactions(start_date=start_date, end_date=end_date)
        logger.info("  → %d kasa işlemi çıkarıldı", len(df))
        return df

    def extract_bank_transactions(self, start_date: Optional[date] = None, end_date: Optional[date] = None):
        logger.info("Banka işlemleri çıkarılıyor...")
        df = self.source.get_bank_transactions(start_date=start_date, end_date=end_date)
        logger.info("  → %d banka işlemi çıkarıldı", len(df))
        return df
