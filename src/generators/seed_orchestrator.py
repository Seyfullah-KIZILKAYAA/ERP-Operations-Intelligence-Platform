"""Tüm veri üreticilerini FK bağımlılık sırasına göre koordine eder."""

import logging

import pandas as pd

from config.settings import Settings
from src.generators.customer_generator import CustomerGenerator
from src.generators.product_generator import ProductGenerator
from src.generators.order_generator import OrderGenerator
from src.generators.invoice_generator import InvoiceGenerator
from src.generators.dispatch_generator import DispatchGenerator
from src.generators.stock_move_generator import StockMoveGenerator
from src.generators.cash_bank_generator import CashBankGenerator

logger = logging.getLogger(__name__)


class SeedOrchestrator:
    """Tüm Faker generator'ları bağımlılık sırasına göre çalıştırır.

    Sıra:
    1. Müşteriler (bağımsız)
    2. Ürünler (bağımsız)
    3. Siparişler + Satırları (müşteri + ürün gerektirir)
    4. Faturalar + Satırları (müşteri + ürün gerektirir)
    5. İrsaliyeler (fatura gerektirir)
    6. Stok Hareketleri (fatura satırları + irsaliye gerektirir)
    7. Cari Hesap Hareketleri (müşteri + fatura gerektirir)
    8. Kasa/Banka İşlemleri (müşteri + fatura gerektirir)
    """

    def __init__(self, settings: Settings = None):
        self.settings = settings or Settings()

    def generate_all(self) -> dict[str, pd.DataFrame]:
        """Tüm veriyi üret ve dict olarak döndür."""
        seed = self.settings.faker_seed
        logger.info("Veri uretimi basliyor (seed=%d)...", seed)

        # 1. Master data
        logger.info("Musteriler uretiliyor...")
        customers = CustomerGenerator(
            seed=seed, num_records=self.settings.faker_num_customers
        ).generate()
        logger.info("  -> %d musteri uretildi", len(customers))

        logger.info("Urunler uretiliyor...")
        items = ProductGenerator(
            seed=seed, num_records=self.settings.faker_num_items
        ).generate()
        logger.info("  -> %d urun uretildi", len(items))

        # 2. Siparişler
        logger.info("Siparisler uretiliyor...")
        orders, order_lines = OrderGenerator(
            customers_df=customers,
            items_df=items,
            seed=seed,
            num_records=self.settings.faker_num_orders,
        ).generate()
        logger.info("  -> %d siparis, %d satir uretildi", len(orders), len(order_lines))

        # 3. Faturalar
        logger.info("Faturalar uretiliyor...")
        invoices, invoice_lines = InvoiceGenerator(
            customers_df=customers,
            items_df=items,
            seed=seed,
            num_records=self.settings.faker_num_invoices,
        ).generate()
        logger.info("  -> %d fatura, %d satir uretildi", len(invoices), len(invoice_lines))

        # 4. İrsaliyeler
        logger.info("Irsaliyeler uretiliyor...")
        dispatches = DispatchGenerator(
            invoices_df=invoices, seed=seed
        ).generate()
        logger.info("  -> %d irsaliye uretildi", len(dispatches))

        # 5. Stok Hareketleri
        logger.info("Stok hareketleri uretiliyor...")
        stock_movements = StockMoveGenerator(
            invoice_lines_df=invoice_lines,
            invoices_df=invoices,
            dispatches_df=dispatches,
            seed=seed,
        ).generate()
        logger.info("  -> %d stok hareketi uretildi", len(stock_movements))

        # 6. Cari Hesap / Kasa / Banka
        logger.info("Finansal hareketler uretiliyor...")
        cb_gen = CashBankGenerator(
            invoices_df=invoices, customers_df=customers, seed=seed
        )
        customer_transactions = cb_gen.generate_customer_transactions()
        cash_transactions = cb_gen.generate_cash_transactions()
        bank_transactions = cb_gen.generate_bank_transactions()
        logger.info(
            "  -> %d cari hareket, %d kasa, %d banka islemi uretildi",
            len(customer_transactions), len(cash_transactions), len(bank_transactions),
        )

        data = {
            "customers": customers,
            "items": items,
            "orders": orders,
            "order_lines": order_lines,
            "invoices": invoices,
            "invoice_lines": invoice_lines,
            "dispatches": dispatches,
            "stock_movements": stock_movements,
            "customer_transactions": customer_transactions,
            "cash_transactions": cash_transactions,
            "bank_transactions": bank_transactions,
        }

        total = sum(len(df) for df in data.values())
        logger.info("Toplam %d kayit uretildi.", total)
        return data
