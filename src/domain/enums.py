"""Logo Tiger/Go ERP işlem kodları (TRCODE) ve sabit değerler."""

from enum import IntEnum


# ── Cari Hesap Tipleri (CLCARD.CARDTYPE) ──
class AccountType(IntEnum):
    BUYER = 0       # Alıcı
    SUPPLIER = 1    # Satıcı
    BOTH = 2        # Alıcı-Satıcı


# ── Sipariş İşlem Kodları (ORFICHE.TRCODE) ──
class OrderTrCode(IntEnum):
    PURCHASE = 1    # Alış Siparişi
    SALES = 2       # Satış Siparişi


# ── Fatura İşlem Kodları (INVOICE.TRCODE) ──
class InvoiceTrCode(IntEnum):
    PURCHASE = 1            # Alış Faturası
    RETAIL_SALE = 2         # Perakende Satış Faturası
    WHOLESALE_SALE = 3      # Toptan Satış Faturası
    PURCHASE_RETURN = 4     # Alış İade Faturası
    SALE_RETURN = 5         # Satış İade Faturası
    PURCHASE_PRICE_DIFF = 6 # Alış Fiyat Farkı
    SALE_PRICE_DIFF = 7     # Satış Fiyat Farkı
    PROFORMA = 8            # Proforma Fatura
    PRODUCER = 9            # Müstahsil


# ── İrsaliye / Stok Fişi İşlem Kodları (STFICHE.TRCODE) ──
class DispatchTrCode(IntEnum):
    PURCHASE = 1            # Alış İrsaliyesi
    RETAIL_SALE = 2         # Perakende Satış İrsaliyesi
    WHOLESALE_SALE = 3      # Toptan Satış İrsaliyesi
    CONSIGNMENT_IN = 4      # Konsinye Giriş
    CONSIGNMENT_OUT = 5     # Konsinye Çıkış
    RETURN_IN = 6           # İade Giriş
    RETURN_OUT = 7          # İade Çıkış
    CONSUMPTION = 8         # Sarf Fişi
    PRODUCTION_IN = 9       # Üretimden Giriş
    COUNT_SURPLUS = 10      # Sayım Fazlası
    COUNT_DEFICIT = 11      # Sayım Eksiği
    WASTE = 12              # Fire Fişi
    OPENING = 13            # Devir
    WAREHOUSE_TRANSFER = 25 # Ambar Transfer


# ── Giriş/Çıkış Kodu (IOCODE) ──
class IoCode(IntEnum):
    INPUT = 1               # Giriş
    INTER_WAREHOUSE = 2     # Depolar Arası
    OUTPUT = 3              # Çıkış


# ── Stok Satır Tipleri (STLINE.LINETYPE) ──
class LineType(IntEnum):
    MATERIAL = 0            # Malzeme
    PROMOTION = 1           # Promosyon
    DISCOUNT = 2            # İndirim
    EXPENSE = 3             # Masraf
    SERVICE = 4             # Hizmet


# ── Sipariş Durumu ──
class OrderStatus(IntEnum):
    PENDING = 0             # Onay Bekliyor
    APPROVED = 1            # Onaylandı
    CLOSED = 2              # Kapandı


# ── Cari Hareket İşlem Kodları (CLFLINE.TRCODE) ──
class CustomerTransTrCode(IntEnum):
    CASH = 1                # Nakit
    TRANSFER = 2            # Virman
    CHECK = 3               # Çek
    BOND = 4                # Senet
    CREDIT_CARD = 5         # Kredi Kartı
    INVOICE = 14            # Fatura


# ── Kasa İşlem Kodları ──
class CashTrCode(IntEnum):
    COLLECTION = 1          # Tahsilat
    PAYMENT = 2             # Ödeme
    TRANSFER = 3            # Virman


# ── Para Birimi Kodları ──
class CurrencyCode(IntEnum):
    TRY = 0                 # Türk Lirası
    USD = 1                 # ABD Doları
    EUR = 20                # Euro
    GBP = 2                 # İngiliz Sterlini


# ── Ürün Kategorileri (custom - Logo'da SPECODE ile eşleşir) ──
PRODUCT_CATEGORIES = [
    "Elektronik",
    "Gıda",
    "Tekstil",
    "İnşaat Malzemesi",
    "Otomotiv Yedek Parça",
    "Kimyasal Ürün",
    "Makina Parça",
    "Ofis Malzemesi",
    "Ambalaj",
    "Hammadde",
]
