"""ETL orkestratörü — Extract, Transform, Load akışını yönetir."""

import logging
from datetime import date, timedelta

from config.settings import Settings
from src.adapters.factory import DataSourceFactory
from src.pipeline.extractors import Extractor
from src.pipeline.transformers import Transformer
from src.pipeline.loaders import Loader

logger = logging.getLogger(__name__)


class ETLRunner:
    """ETL pipeline orkestratörü.

    İki mod destekler:
    - Full sync: Tüm veriyi çeker ve yükler (ilk kurulumda)
    - Incremental: Son çalışmadan bu yana değişen veriyi çeker
    """

    def __init__(self, settings: Settings = None):
        self.settings = settings or Settings()
        data_source = DataSourceFactory.create(self.settings)
        self.extractor = Extractor(data_source)
        self.transformer = Transformer()
        self.loader = Loader(self.settings.database_url)

    def run_full_sync(self) -> dict:
        """Tüm veriyi çek, temizle ve yükle."""
        logger.info("=" * 60)
        logger.info("FULL ETL SYNC BAŞLIYOR")
        logger.info("Veri kaynağı: %s", self.settings.data_source)
        logger.info("=" * 60)

        results = {}

        # 1. Master data
        customers = self.extractor.extract_customers()
        customers = self.transformer.transform_customers(customers)
        results["customers"] = self.loader.load_customers(customers)

        items = self.extractor.extract_items()
        items = self.transformer.transform_items(items)
        results["items"] = self.loader.load_items(items)

        # 2. Siparişler
        orders, order_lines = self.extractor.extract_orders()
        orders, order_lines = self.transformer.transform_orders(orders, order_lines)
        results["orders"] = self.loader.load_orders(orders, order_lines)

        # 3. Faturalar
        invoices, invoice_lines = self.extractor.extract_invoices()
        invoices, invoice_lines = self.transformer.transform_invoices(invoices, invoice_lines)
        results["invoices"] = self.loader.load_invoices(invoices, invoice_lines)

        # 4. İrsaliyeler
        dispatches = self.extractor.extract_dispatches()
        dispatches = self.transformer.transform_dispatches(dispatches)
        results["dispatches"] = self.loader.load_dispatches(dispatches)

        # 5. Stok Hareketleri
        stock_moves = self.extractor.extract_stock_movements()
        stock_moves = self.transformer.transform_stock_movements(stock_moves)
        results["stock_movements"] = self.loader.load_stock_movements(stock_moves)

        # 6. Finansal hareketler
        cust_trans = self.extractor.extract_customer_transactions()
        cust_trans = self.transformer.transform_customer_transactions(cust_trans)
        results["customer_transactions"] = self.loader.load_customer_transactions(cust_trans)

        cash_trans = self.extractor.extract_cash_transactions()
        cash_trans = self.transformer.transform_cash_transactions(cash_trans)
        results["cash_transactions"] = self.loader.load_cash_transactions(cash_trans)

        bank_trans = self.extractor.extract_bank_transactions()
        bank_trans = self.transformer.transform_bank_transactions(bank_trans)
        results["bank_transactions"] = self.loader.load_bank_transactions(bank_trans)

        total = sum(results.values())
        logger.info("=" * 60)
        logger.info("ETL TAMAMLANDI — Toplam %d kayıt yüklendi", total)
        logger.info("Detay: %s", results)
        logger.info("=" * 60)

        return results

    def run_incremental(self, since: date = None) -> dict:
        """Son tarihten itibaren değişen veriyi çek."""
        since = since or (date.today() - timedelta(days=1))
        logger.info("Incremental ETL: %s'den itibaren", since)

        results = {}

        # Master data her zaman full sync
        customers = self.extractor.extract_customers()
        customers = self.transformer.transform_customers(customers)
        results["customers"] = self.loader.load_customers(customers)

        items = self.extractor.extract_items()
        items = self.transformer.transform_items(items)
        results["items"] = self.loader.load_items(items)

        # Transaction data tarih filtreli
        invoices, lines = self.extractor.extract_invoices(start_date=since)
        invoices, lines = self.transformer.transform_invoices(invoices, lines)
        results["invoices"] = self.loader.load_invoices(invoices, lines)

        logger.info("Incremental ETL tamamlandı: %s", results)
        return results
