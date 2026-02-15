"""Soyut veri kaynağı arayüzü — tüm adaptörlerin uyması gereken kontrat."""

from abc import ABC, abstractmethod
from datetime import date
from typing import Optional

import pandas as pd


class ErpDataSource(ABC):
    """ERP veri kaynağı soyut arayüzü.

    FakerDataSource ve LogoApiDataSource bu arayüzü uygular.
    ETL pipeline, ML engine ve API katmanı sadece bu arayüzü görür;
    verinin Faker'dan mı yoksa Logo'dan mı geldiğini bilmez.
    """

    @abstractmethod
    def get_customers(self, active_only: bool = True) -> pd.DataFrame:
        """Cari hesap kartlarını getir."""
        ...

    @abstractmethod
    def get_items(self, active_only: bool = True) -> pd.DataFrame:
        """Stok/malzeme kartlarını getir."""
        ...

    @abstractmethod
    def get_orders(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[int] = None,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Sipariş fişlerini getir. (headers_df, lines_df) döner."""
        ...

    @abstractmethod
    def get_invoices(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[int] = None,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Faturaları getir. (headers_df, lines_df) döner."""
        ...

    @abstractmethod
    def get_dispatches(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> pd.DataFrame:
        """İrsaliyeleri getir."""
        ...

    @abstractmethod
    def get_stock_movements(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        item_id: Optional[int] = None,
    ) -> pd.DataFrame:
        """Stok hareketlerini getir."""
        ...

    @abstractmethod
    def get_customer_transactions(
        self,
        customer_id: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> pd.DataFrame:
        """Cari hesap hareketlerini getir."""
        ...

    @abstractmethod
    def get_cash_transactions(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> pd.DataFrame:
        """Kasa işlemlerini getir."""
        ...

    @abstractmethod
    def get_bank_transactions(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> pd.DataFrame:
        """Banka işlemlerini getir."""
        ...

    @abstractmethod
    def test_connection(self) -> bool:
        """Veri kaynağının erişilebilir olduğunu doğrula."""
        ...
