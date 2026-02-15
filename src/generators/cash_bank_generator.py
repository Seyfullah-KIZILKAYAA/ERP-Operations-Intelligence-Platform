"""Logo-uyumlu kasa ve banka işlemleri üretimi."""

import random
from datetime import timedelta

import numpy as np
import pandas as pd


class CashBankGenerator:
    def __init__(self, invoices_df: pd.DataFrame, customers_df: pd.DataFrame, seed: int = 42):
        random.seed(seed)
        np.random.seed(seed)
        self.invoices = invoices_df
        self.customers = customers_df

    def generate_customer_transactions(self) -> pd.DataFrame:
        """Cari hesap hareketleri (LG_XXX_CLFLINE)."""
        records = []
        idx = 1

        for _, inv in self.invoices.iterrows():
            # Fatura kaydı → borç/alacak hareketi
            is_sale = int(inv["transaction_type"]) in (2, 3)
            amount = float(inv["net_total"])

            records.append({
                "logo_logical_ref": idx,
                "customer_id": int(inv["customer_id"]),
                "transaction_date": inv["invoice_date"],
                "transaction_type": 14,  # Fatura
                "module_number": 4,      # Fatura modülü
                "transaction_no": inv["invoice_number"],
                "debit": amount if is_sale else 0,
                "credit": 0 if is_sale else amount,
                "balance": 0,  # ETL'de hesaplanacak
                "currency_code": 0,
                "exchange_rate": 1.0,
                "description": f"Fatura: {inv['invoice_number']}",
                "is_cancelled": False,
            })
            idx += 1

            # %70 olasılıkla tahsilat/ödeme ekle
            if random.random() < 0.7:
                pay_date = pd.to_datetime(inv["invoice_date"]) + timedelta(
                    days=random.randint(0, int(inv.get("payment_term_days", 30) or 30))
                )
                pay_type = random.choices([1, 3, 5], weights=[40, 30, 30])[0]
                records.append({
                    "logo_logical_ref": idx,
                    "customer_id": int(inv["customer_id"]),
                    "transaction_date": pay_date.date(),
                    "transaction_type": pay_type,
                    "module_number": 5,
                    "transaction_no": f"TAH{idx:06d}",
                    "debit": 0 if is_sale else amount,
                    "credit": amount if is_sale else 0,
                    "balance": 0,
                    "currency_code": 0,
                    "exchange_rate": 1.0,
                    "description": f"Tahsilat: {inv['invoice_number']}",
                    "is_cancelled": False,
                })
                idx += 1

        return pd.DataFrame(records)

    def generate_cash_transactions(self) -> pd.DataFrame:
        """Kasa işlemleri (LG_XXX_KSLINES)."""
        records = []
        # Fatura bazlı nakit işlemler
        cash_invoices = self.invoices[
            self.invoices["payment_term_days"] == 0
        ].sample(frac=0.3, random_state=42)

        for idx, (_, inv) in enumerate(cash_invoices.iterrows(), 1):
            is_sale = int(inv["transaction_type"]) in (2, 3)
            records.append({
                "logo_logical_ref": idx,
                "cash_register_id": random.randint(1, 3),
                "transaction_date": inv["invoice_date"],
                "transaction_type": 1 if is_sale else 2,
                "amount": float(inv["net_total"]),
                "sign": 0 if is_sale else 1,  # 0=Giriş, 1=Çıkış
                "customer_id": int(inv["customer_id"]),
                "description": f"Kasa: {inv['invoice_number']}",
                "currency_code": 0,
                "exchange_rate": 1.0,
                "is_cancelled": False,
            })

        return pd.DataFrame(records)

    def generate_bank_transactions(self) -> pd.DataFrame:
        """Banka işlemleri (LG_XXX_BNFLINE)."""
        records = []
        bank_invoices = self.invoices[
            self.invoices["payment_term_days"] > 0
        ].sample(frac=0.5, random_state=42)

        for idx, (_, inv) in enumerate(bank_invoices.iterrows(), 1):
            is_sale = int(inv["transaction_type"]) in (2, 3)
            pay_date = pd.to_datetime(inv["invoice_date"]) + timedelta(
                days=int(inv["payment_term_days"] or 30)
            )
            records.append({
                "logo_logical_ref": idx,
                "bank_account_id": random.randint(1, 5),
                "transaction_date": pay_date.date(),
                "transaction_type": 1 if is_sale else 2,
                "amount": float(inv["net_total"]),
                "sign": 0 if is_sale else 1,
                "customer_id": int(inv["customer_id"]),
                "description": f"Havale: {inv['invoice_number']}",
                "currency_code": 0,
                "exchange_rate": 1.0,
                "is_cancelled": False,
            })

        return pd.DataFrame(records)
