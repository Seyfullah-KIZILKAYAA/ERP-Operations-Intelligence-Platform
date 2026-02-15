"""Logo Tiger/Go REST API adaptörü.

Logo kurulduğunda bu adaptör aktif edilir (.env → DATA_SOURCE=logo).
Şu an iskelet olarak oluşturulmuştur; Logo REST API erişimi
sağlandığında doldurulacaktır.
"""

from datetime import date
from typing import Optional

import pandas as pd
import requests

from config.settings import Settings
from src.adapters.base import ErpDataSource


class LogoApiDataSource(ErpDataSource):
    """Logo Tiger/Go REST API (j-Platform) üzerinden veri çeker.

    Logo REST API:
    - Base URL: http://{host}:{port}/api/v1
    - Auth: Bearer token (POST ile alınır)
    - Resources: /arps (cari), /items (stok), /salesorders, /salesinvoices, vb.
    """

    def __init__(self, settings: Settings):
        self.base_url = f"http://{settings.logo_host}:{settings.logo_port}/api/v1"
        self.username = settings.logo_username
        self.password = settings.logo_password
        self.company = settings.logo_company_number
        self.period = settings.logo_period_number
        self._token: Optional[str] = None

    def _authenticate(self) -> str:
        resp = requests.post(
            f"{self.base_url}/token",
            auth=(self.username, self.password),
            headers={
                "Content-Type": "application/json",
                "X-Company": str(self.company),
                "X-Period": str(self.period),
            },
            timeout=30,
        )
        resp.raise_for_status()
        self._token = resp.json()["access_token"]
        return self._token

    def _headers(self) -> dict:
        if not self._token:
            self._authenticate()
        return {"Authorization": f"Bearer {self._token}", "Content-Type": "application/json"}

    def _fetch(self, resource: str, params: dict = None) -> list[dict]:
        all_records = []
        params = params or {}
        params.setdefault("limit", 1000)
        offset = 0

        while True:
            params["offset"] = offset
            resp = requests.get(
                f"{self.base_url}/{resource}",
                headers=self._headers(),
                params=params,
                timeout=60,
            )
            if resp.status_code == 401:
                self._authenticate()
                continue
            resp.raise_for_status()
            records = resp.json()
            if not records:
                break
            all_records.extend(records)
            if len(records) < params["limit"]:
                break
            offset += params["limit"]

        return all_records

    # ── Arayüz Implementasyonları ──
    # Logo REST API erişimi sağlandığında field mapping eklenecek.

    def get_customers(self, active_only: bool = True) -> pd.DataFrame:
        params = {"filter": "ACTIVE eq 0"} if active_only else {}
        records = self._fetch("arps", params)
        return self._map_customers(records)

    def _map_customers(self, records: list[dict]) -> pd.DataFrame:
        mapping = {
            "LOGICALREF": "logo_logical_ref", "CODE": "code",
            "DEFINITION_": "title", "TAXOFFICE": "tax_office",
            "TAXNR": "tax_number", "TCKNO": "tc_identity",
            "CARDTYPE": "account_type", "CITY": "city",
            "TOWN": "district", "ADDR1": "address",
            "TELNRS1": "phone", "EMAILADDR": "email",
            "INCHARGE": "contact_name", "CREDITLIMIT": "credit_limit",
            "SPECODE": "special_code", "GROUPCODE": "group_code",
            "ACTIVE": "is_active",
        }
        df = pd.DataFrame(records)
        if df.empty:
            return pd.DataFrame(columns=list(mapping.values()))
        df = df.rename(columns=mapping)
        df["is_active"] = df["is_active"].apply(lambda x: x == 0)
        return df[list(mapping.values())]

    def get_items(self, active_only=True) -> pd.DataFrame:
        params = {"filter": "ACTIVE eq 0"} if active_only else {}
        records = self._fetch("items", params)
        # TODO: _map_items implementasyonu
        return pd.DataFrame(records)

    def get_orders(self, start_date=None, end_date=None, transaction_type=None):
        # TODO: Logo REST /salesorders ve /purchorders endpoint'leri
        raise NotImplementedError("Logo sipariş API'si henüz implemente edilmedi")

    def get_invoices(self, start_date=None, end_date=None, transaction_type=None):
        # TODO: Logo REST /salesinvoices ve /purchinvoices
        raise NotImplementedError("Logo fatura API'si henüz implemente edilmedi")

    def get_dispatches(self, start_date=None, end_date=None):
        raise NotImplementedError("Logo irsaliye API'si henüz implemente edilmedi")

    def get_stock_movements(self, start_date=None, end_date=None, item_id=None):
        raise NotImplementedError("Logo stok hareketi API'si henüz implemente edilmedi")

    def get_customer_transactions(self, customer_id=None, start_date=None, end_date=None):
        raise NotImplementedError("Logo cari hareket API'si henüz implemente edilmedi")

    def get_cash_transactions(self, start_date=None, end_date=None):
        raise NotImplementedError("Logo kasa API'si henüz implemente edilmedi")

    def get_bank_transactions(self, start_date=None, end_date=None):
        raise NotImplementedError("Logo banka API'si henüz implemente edilmedi")

    def test_connection(self) -> bool:
        try:
            self._authenticate()
            return True
        except Exception:
            return False
