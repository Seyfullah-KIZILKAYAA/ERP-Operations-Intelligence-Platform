"""Veritabanini Faker verileriyle doldur."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.logging_config import setup_logging
from config.settings import Settings
from src.database.engine import create_all_tables, drop_all_tables, get_engine
from src.generators.seed_orchestrator import SeedOrchestrator

setup_logging()

import logging
logger = logging.getLogger(__name__)

import numpy as np
import pandas as pd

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

# FK bagimlilik sirasi - parent tablolar once
LOAD_ORDER = [
    "customers", "items",
    "orders", "order_lines",
    "invoices", "invoice_lines",
    "dispatches", "stock_movements",
    "customer_transactions",
    "cash_transactions", "bank_transactions",
]

# logo_logical_ref -> id eslemesi gerektiren FK sutunlari
FK_REMAP = {
    "orders": {"customer_id": "customers"},
    "order_lines": {"order_id": "orders", "item_id": "items"},
    "invoices": {"customer_id": "customers"},
    "invoice_lines": {"invoice_id": "invoices", "item_id": "items"},
    "dispatches": {"customer_id": "customers", "invoice_id": "invoices"},
    "stock_movements": {
        "dispatch_id": "dispatches", "invoice_id": "invoices",
        "item_id": "items", "customer_id": "customers",
    },
    "customer_transactions": {"customer_id": "customers"},
    "cash_transactions": {"customer_id": "customers"},
    "bank_transactions": {"customer_id": "customers"},
}

# Nullable FK kolonlari (None/NaN olabilir)
NULLABLE_FK_COLS = {"dispatch_id", "invoice_id", "customer_id"}


def main():
    settings = Settings()
    logger.info("Mevcut tablolar siliniyor...")
    drop_all_tables(settings)
    logger.info("Veritabani tablolari olusturuluyor...")
    create_all_tables(settings)

    logger.info("Faker verileri uretiliyor...")
    orchestrator = SeedOrchestrator(settings)
    data = orchestrator.generate_all()

    engine = get_engine(settings)

    # Her tablo icin logo_logical_ref -> gercek DB id eslemesi tut
    id_maps: dict[str, dict[int, int]] = {}

    for table_key in LOAD_ORDER:
        df = data[table_key].copy()
        db_table = TABLE_MAP[table_key]

        # FK remapping: logo_logical_ref -> actual DB id
        if table_key in FK_REMAP:
            for fk_col, parent_key in FK_REMAP[table_key].items():
                if parent_key in id_maps and fk_col in df.columns:
                    # NaN/None degerleri koruyarak maple
                    mapping = id_maps[parent_key]
                    df[fk_col] = df[fk_col].map(
                        lambda x, m=mapping: m.get(x) if pd.notna(x) else None
                    )

        # logo_logical_ref sutununu kaldir (DB auto-increment kullanacak)
        if "logo_logical_ref" in df.columns:
            logical_refs = df["logo_logical_ref"].tolist()
            df = df.drop(columns=["logo_logical_ref"])
        else:
            logical_refs = None

        # Integer FK kolonlarindaki NaN'leri None'a cevir (PostgreSQL uyumu)
        for col in df.columns:
            if col.endswith("_id") and df[col].dtype == "float64":
                df[col] = df[col].astype("Int64")  # Nullable integer

        # PostgreSQL'e yukle
        df.to_sql(
            name=db_table,
            con=engine,
            if_exists="append",
            index=False,
            chunksize=500,
            method="multi",
        )

        # ID eslemesini kaydet
        if logical_refs is not None:
            result = pd.read_sql(
                f"SELECT id FROM {db_table} ORDER BY id", engine
            )
            actual_ids = result["id"].tolist()
            if len(actual_ids) >= len(logical_refs):
                # Son eklenen kayitlari esle
                recent_ids = actual_ids[-len(logical_refs):]
                id_maps[table_key] = dict(zip(logical_refs, recent_ids))

        logger.info("  %s: %d kayit yuklendi", db_table, len(df))

    logger.info("Veritabani basariyla dolduruldu!")


if __name__ == "__main__":
    main()
