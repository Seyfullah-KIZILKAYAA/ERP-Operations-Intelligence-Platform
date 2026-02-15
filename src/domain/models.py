"""SQLAlchemy ORM modelleri — Logo Tiger/Go veri yapısına uyumlu."""

from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    Index,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


# ═══════════════════════════════════════════════════
# ANA ERP TABLOLARI
# ═══════════════════════════════════════════════════


class Customer(Base):
    """Cari Hesap Kartları — Logo: LG_XXX_CLCARD"""

    __tablename__ = "erp_customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    code = Column(String(25), nullable=False, unique=True)
    title = Column(String(200), nullable=False)
    tax_office = Column(String(50))
    tax_number = Column(String(11))
    tc_identity = Column(String(11))
    account_type = Column(SmallInteger, default=0)  # 0=Alıcı, 1=Satıcı, 2=İkisi
    city = Column(String(50))
    district = Column(String(50))
    address = Column(Text)
    phone = Column(String(30))
    email = Column(String(100))
    contact_name = Column(String(100))
    credit_limit = Column(Numeric(18, 2), default=0)
    special_code = Column(String(10))
    group_code = Column(String(10))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # İlişkiler
    orders = relationship("Order", back_populates="customer")
    invoices = relationship("Invoice", back_populates="customer")
    dispatches = relationship("Dispatch", back_populates="customer")
    customer_transactions = relationship("CustomerTransaction", back_populates="customer")
    segment = relationship("CustomerSegment", back_populates="customer", uselist=False)

    __table_args__ = (
        Index("idx_customers_account_type", "account_type"),
        Index("idx_customers_city", "city"),
        Index("idx_customers_group_code", "group_code"),
    )


class Item(Base):
    """Stok Kartları / Malzeme Kartları — Logo: LG_XXX_ITEMS"""

    __tablename__ = "erp_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    code = Column(String(25), nullable=False, unique=True)
    name = Column(String(200), nullable=False)
    auxiliary_code = Column(String(25))
    group_code = Column(String(10))
    producer_code = Column(String(25))
    primary_unit = Column(String(10), nullable=False, default="AD")
    vat_rate = Column(Numeric(5, 2), default=20)
    category = Column(String(50))
    min_stock_level = Column(Numeric(18, 3), default=0)
    max_stock_level = Column(Numeric(18, 3), default=0)
    avg_cost = Column(Numeric(18, 4), default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index("idx_items_group_code", "group_code"),
        Index("idx_items_category", "category"),
    )


class Order(Base):
    """Sipariş Fişleri — Logo: LG_XXX_YY_ORFICHE"""

    __tablename__ = "erp_orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    order_number = Column(String(17), nullable=False, unique=True)
    order_date = Column(Date, nullable=False)
    order_time = Column(Integer, default=0)
    transaction_type = Column(SmallInteger, nullable=False)  # 1=Alış, 2=Satış
    customer_id = Column(Integer, ForeignKey("erp_customers.id"))
    source_warehouse = Column(SmallInteger)
    dest_warehouse = Column(SmallInteger)
    notes = Column(Text)
    gross_total = Column(Numeric(18, 2), default=0)
    net_total = Column(Numeric(18, 2), default=0)
    total_vat = Column(Numeric(18, 2), default=0)
    total_discounts = Column(Numeric(18, 2), default=0)
    currency_code = Column(SmallInteger, default=0)
    exchange_rate = Column(Numeric(18, 6), default=1)
    status = Column(SmallInteger, default=0)  # 0=Bekliyor, 1=Onaylandı, 2=Kapandı
    is_cancelled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    customer = relationship("Customer", back_populates="orders")
    lines = relationship("OrderLine", back_populates="order", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_orders_customer", "customer_id"),
        Index("idx_orders_date", "order_date"),
        Index("idx_orders_type", "transaction_type"),
    )


class OrderLine(Base):
    """Sipariş Satırları — Logo: LG_XXX_YY_ORFLINE"""

    __tablename__ = "erp_order_lines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    order_id = Column(Integer, ForeignKey("erp_orders.id", ondelete="CASCADE"))
    line_number = Column(SmallInteger, nullable=False)
    item_id = Column(Integer, ForeignKey("erp_items.id"))
    quantity = Column(Numeric(18, 3), nullable=False)
    unit_price = Column(Numeric(18, 4), nullable=False)
    total = Column(Numeric(18, 2), nullable=False)
    vat_rate = Column(Numeric(5, 2), default=20)
    vat_amount = Column(Numeric(18, 2), default=0)
    discount_rate = Column(Numeric(5, 2), default=0)
    discount_amount = Column(Numeric(18, 2), default=0)
    net_total = Column(Numeric(18, 2), nullable=False)
    is_closed = Column(Boolean, default=False)
    shipped_quantity = Column(Numeric(18, 3), default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    order = relationship("Order", back_populates="lines")

    __table_args__ = (
        Index("idx_order_lines_order", "order_id"),
        Index("idx_order_lines_item", "item_id"),
    )


class Invoice(Base):
    """Faturalar — Logo: LG_XXX_YY_INVOICE"""

    __tablename__ = "erp_invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    invoice_number = Column(String(17), nullable=False, unique=True)
    invoice_date = Column(Date, nullable=False)
    invoice_time = Column(Integer, default=0)
    transaction_type = Column(SmallInteger, nullable=False)
    customer_id = Column(Integer, ForeignKey("erp_customers.id"))
    source_warehouse = Column(SmallInteger)
    document_number = Column(String(25))
    gross_total = Column(Numeric(18, 2), default=0)
    net_total = Column(Numeric(18, 2), default=0)
    total_vat = Column(Numeric(18, 2), default=0)
    total_discounts = Column(Numeric(18, 2), default=0)
    total_expenses = Column(Numeric(18, 2), default=0)
    currency_code = Column(SmallInteger, default=0)
    exchange_rate = Column(Numeric(18, 6), default=1)
    payment_term_days = Column(Integer, default=0)
    due_date = Column(Date)
    is_cancelled = Column(Boolean, default=False)
    is_dispatched = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    customer = relationship("Customer", back_populates="invoices")
    lines = relationship("InvoiceLine", back_populates="invoice", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_invoices_customer", "customer_id"),
        Index("idx_invoices_date", "invoice_date"),
        Index("idx_invoices_type", "transaction_type"),
    )


class InvoiceLine(Base):
    """Fatura Satırları — Logo: LG_XXX_YY_STLINE (INVOICEREF set)"""

    __tablename__ = "erp_invoice_lines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    invoice_id = Column(Integer, ForeignKey("erp_invoices.id", ondelete="CASCADE"))
    line_number = Column(SmallInteger, nullable=False)
    line_type = Column(SmallInteger, default=0)  # 0=Malzeme
    item_id = Column(Integer, ForeignKey("erp_items.id"))
    quantity = Column(Numeric(18, 3), nullable=False)
    unit_price = Column(Numeric(18, 4), nullable=False)
    total = Column(Numeric(18, 2), nullable=False)
    vat_rate = Column(Numeric(5, 2), default=20)
    vat_amount = Column(Numeric(18, 2), default=0)
    discount_rate = Column(Numeric(5, 2), default=0)
    discount_amount = Column(Numeric(18, 2), default=0)
    net_total = Column(Numeric(18, 2), nullable=False)
    cost_total = Column(Numeric(18, 2), default=0)
    source_warehouse = Column(SmallInteger)
    dest_warehouse = Column(SmallInteger)
    io_code = Column(SmallInteger)  # 1=Giriş, 3=Çıkış
    created_at = Column(DateTime, default=datetime.utcnow)

    invoice = relationship("Invoice", back_populates="lines")

    __table_args__ = (
        Index("idx_invoice_lines_invoice", "invoice_id"),
        Index("idx_invoice_lines_item", "item_id"),
    )


class Dispatch(Base):
    """İrsaliyeler / Stok Fişleri — Logo: LG_XXX_YY_STFICHE"""

    __tablename__ = "erp_dispatches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    dispatch_number = Column(String(17), nullable=False, unique=True)
    dispatch_date = Column(Date, nullable=False)
    transaction_type = Column(SmallInteger, nullable=False)
    customer_id = Column(Integer, ForeignKey("erp_customers.id"))
    source_warehouse = Column(SmallInteger)
    dest_warehouse = Column(SmallInteger)
    io_code = Column(SmallInteger)
    gross_total = Column(Numeric(18, 2), default=0)
    net_total = Column(Numeric(18, 2), default=0)
    total_vat = Column(Numeric(18, 2), default=0)
    invoice_id = Column(Integer, ForeignKey("erp_invoices.id"))
    is_cancelled = Column(Boolean, default=False)
    is_invoiced = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    customer = relationship("Customer", back_populates="dispatches")

    __table_args__ = (
        Index("idx_dispatches_customer", "customer_id"),
        Index("idx_dispatches_date", "dispatch_date"),
    )


class StockMovement(Base):
    """Stok Hareketleri — Logo: LG_XXX_YY_STLINE"""

    __tablename__ = "erp_stock_movements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    dispatch_id = Column(Integer, ForeignKey("erp_dispatches.id"))
    invoice_id = Column(Integer, ForeignKey("erp_invoices.id"))
    item_id = Column(Integer, ForeignKey("erp_items.id"), nullable=False)
    transaction_date = Column(Date, nullable=False)
    transaction_type = Column(SmallInteger, nullable=False)
    line_type = Column(SmallInteger, default=0)
    io_code = Column(SmallInteger, nullable=False)
    quantity = Column(Numeric(18, 3), nullable=False)
    unit_price = Column(Numeric(18, 4), nullable=False)
    total = Column(Numeric(18, 2), nullable=False)
    source_warehouse = Column(SmallInteger)
    dest_warehouse = Column(SmallInteger)
    customer_id = Column(Integer, ForeignKey("erp_customers.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("idx_stock_moves_item", "item_id"),
        Index("idx_stock_moves_date", "transaction_date"),
        Index("idx_stock_moves_dispatch", "dispatch_id"),
    )


class CustomerTransaction(Base):
    """Cari Hesap Hareketleri — Logo: LG_XXX_YY_CLFLINE"""

    __tablename__ = "erp_customer_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    customer_id = Column(Integer, ForeignKey("erp_customers.id"), nullable=False)
    transaction_date = Column(Date, nullable=False)
    transaction_type = Column(SmallInteger, nullable=False)
    module_number = Column(SmallInteger)
    transaction_no = Column(String(17))
    debit = Column(Numeric(18, 2), default=0)
    credit = Column(Numeric(18, 2), default=0)
    balance = Column(Numeric(18, 2), default=0)
    currency_code = Column(SmallInteger, default=0)
    exchange_rate = Column(Numeric(18, 6), default=1)
    description = Column(Text)
    is_cancelled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="customer_transactions")

    __table_args__ = (
        Index("idx_cust_trans_customer", "customer_id"),
        Index("idx_cust_trans_date", "transaction_date"),
    )


class CashTransaction(Base):
    """Kasa İşlemleri — Logo: LG_XXX_YY_KSLINES"""

    __tablename__ = "erp_cash_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    cash_register_id = Column(SmallInteger, nullable=False)
    transaction_date = Column(Date, nullable=False)
    transaction_type = Column(SmallInteger, nullable=False)
    amount = Column(Numeric(18, 2), nullable=False)
    sign = Column(SmallInteger, nullable=False)  # 0=Giriş, 1=Çıkış
    customer_id = Column(Integer, ForeignKey("erp_customers.id"))
    description = Column(Text)
    currency_code = Column(SmallInteger, default=0)
    exchange_rate = Column(Numeric(18, 6), default=1)
    is_cancelled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class BankTransaction(Base):
    """Banka İşlemleri — Logo: LG_XXX_YY_BNFLINE"""

    __tablename__ = "erp_bank_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    logo_logical_ref = Column(Integer, unique=True)
    bank_account_id = Column(SmallInteger, nullable=False)
    transaction_date = Column(Date, nullable=False)
    transaction_type = Column(SmallInteger, nullable=False)
    amount = Column(Numeric(18, 2), nullable=False)
    sign = Column(SmallInteger, nullable=False)
    customer_id = Column(Integer, ForeignKey("erp_customers.id"))
    description = Column(Text)
    currency_code = Column(SmallInteger, default=0)
    exchange_rate = Column(Numeric(18, 6), default=1)
    is_cancelled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


# ═══════════════════════════════════════════════════
# ML SONUÇ TABLOLARI
# ═══════════════════════════════════════════════════


class Forecast(Base):
    """Prophet tahmin sonuçları."""

    __tablename__ = "ml_forecasts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_name = Column(String(50), nullable=False)
    forecast_date = Column(Date, nullable=False)
    metric_name = Column(String(50), nullable=False)
    predicted_value = Column(Numeric(18, 2), nullable=False)
    lower_bound = Column(Numeric(18, 2))
    upper_bound = Column(Numeric(18, 2))
    confidence_level = Column(Numeric(5, 4), default=0.95)
    created_at = Column(DateTime, default=datetime.utcnow)


class Anomaly(Base):
    """Isolation Forest anomali tespitleri."""

    __tablename__ = "ml_anomalies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    detected_at = Column(DateTime, default=datetime.utcnow)
    entity_type = Column(String(30), nullable=False)
    entity_id = Column(Integer, nullable=False)
    anomaly_score = Column(Numeric(8, 6), nullable=False)
    anomaly_type = Column(String(50))
    description = Column(Text)
    is_reviewed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class CustomerSegment(Base):
    """K-Means RFM müşteri segmentleri."""

    __tablename__ = "ml_customer_segments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey("erp_customers.id"), unique=True)
    segment_id = Column(SmallInteger, nullable=False)
    segment_label = Column(String(50), nullable=False)
    recency_score = Column(SmallInteger)
    frequency_score = Column(SmallInteger)
    monetary_score = Column(SmallInteger)
    rfm_score = Column(String(3))
    recency_days = Column(Integer)
    frequency_count = Column(Integer)
    monetary_total = Column(Numeric(18, 2))
    last_calculated = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="segment")


class ModelMetadata(Base):
    """ML model versiyonları ve metrikleri."""

    __tablename__ = "ml_model_metadata"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_name = Column(String(50), nullable=False)
    version = Column(String(20), nullable=False)
    trained_at = Column(DateTime, default=datetime.utcnow)
    metrics = Column(JSONB)
    parameters = Column(JSONB)
    artifact_path = Column(String(200))
    is_active = Column(Boolean, default=True)


class AiReport(Base):
    """Groq ile üretilen AI raporları."""

    __tablename__ = "ai_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    report_type = Column(String(30), nullable=False)
    report_date = Column(Date, nullable=False)
    content = Column(Text, nullable=False)
    model_used = Column(String(50))
    prompt_tokens = Column(Integer)
    completion_tokens = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
