# ERPO Power BI — DAX Measures

## PostgreSQL Bağlantısı
```
Veri Al → PostgreSQL Veritabanı
Sunucu: localhost
Veritabanı: erpo_db
Kullanıcı: erpo_user
```

## Veri Modeli İlişkileri
```
erp_orders.customer_id        → erp_customers.id
erp_order_lines.order_id      → erp_orders.id
erp_order_lines.item_id       → erp_items.id
erp_invoices.customer_id      → erp_customers.id
erp_invoice_lines.invoice_id  → erp_invoices.id
erp_invoice_lines.item_id     → erp_items.id
erp_dispatches.customer_id    → erp_customers.id
ml_customer_segments.customer_id → erp_customers.id
ml_anomalies.entity_id        → erp_invoices.id
```

## KPI Measures

```dax
// Toplam Gelir (Satış Faturaları)
Total Revenue =
    CALCULATE(
        SUM(erp_invoices[net_total]),
        erp_invoices[transaction_type] IN {2, 3},
        erp_invoices[is_cancelled] = FALSE
    )

// Sipariş Sayısı
Order Count =
    COUNTROWS(
        FILTER(erp_orders, erp_orders[is_cancelled] = FALSE)
    )

// Fatura Sayısı
Invoice Count =
    COUNTROWS(
        FILTER(erp_invoices, erp_invoices[is_cancelled] = FALSE)
    )

// Ortalama Fatura Değeri
Avg Invoice Value =
    DIVIDE([Total Revenue], [Invoice Count], 0)

// Aylık Büyüme %
MoM Growth % =
    VAR ThisMonth = [Total Revenue]
    VAR PrevMonth =
        CALCULATE(
            [Total Revenue],
            DATEADD(erp_invoices[invoice_date], -1, MONTH)
        )
    RETURN DIVIDE(ThisMonth - PrevMonth, PrevMonth, 0) * 100

// Aktif Müşteri Sayısı
Active Customers =
    COUNTROWS(
        FILTER(erp_customers, erp_customers[is_active] = TRUE)
    )

// Anomali Sayısı
Anomaly Count = COUNTROWS(ml_anomalies)

// Anomali Oranı %
Anomaly Rate % =
    DIVIDE([Anomaly Count], [Invoice Count], 0) * 100

// VIP Müşteri Sayısı
VIP Customers =
    CALCULATE(
        COUNTROWS(ml_customer_segments),
        ml_customer_segments[segment_label] = "Champions"
    )

// Gecikmiş Fatura Tutarı
Overdue Amount =
    CALCULATE(
        SUM(erp_invoices[net_total]),
        erp_invoices[due_date] < TODAY(),
        erp_invoices[is_cancelled] = FALSE,
        erp_invoices[transaction_type] IN {2, 3}
    )

// Tahmin Edilen Gelecek Ay Gelir
Forecasted Revenue =
    CALCULATE(
        SUM(ml_forecasts[predicted_value]),
        ml_forecasts[forecast_date] >= TODAY(),
        ml_forecasts[forecast_date] < EDATE(TODAY(), 1)
    )
```

## 4 Sayfa Tasarımı

### Sayfa 1: Executive Overview
- 4 KPI Kartı: Total Revenue, Order Count, Active Customers, Anomaly Count
- Çizgi Grafik: Aylık gelir trendi
- Yatay Çubuk: Kategori bazında gelir
- Halka Grafik: Müşteri tipine göre gelir (account_type)
- Tablo: Top 10 müşteri
- Filtreler: Tarih, Şehir, Müşteri tipi

### Sayfa 2: Anomali Raporu
- 3 KPI: Anomaly Count, Anomaly Rate %, Toplam Riskli Tutar
- Scatter: net_total vs anomaly_score
- Detay Tablosu: invoice_id, müşteri, tutar, skor
- Çubuk Grafik: Ay bazında anomali dağılımı

### Sayfa 3: Müşteri Segmentasyonu
- 5 KPI Kartı: Her segment için müşteri sayısı
- Pasta Grafik: Segmente göre gelir dağılımı
- Scatter: Recency vs Monetary (renk=segment)
- Tablo: Segment bazında ortalama RFM

### Sayfa 4: Tahmin & Öngörü
- 3 KPI: Tahmin Gelir, Büyüme %, Güven Aralığı
- Çizgi Grafik: Gerçek vs Tahmin (güven bandı ile)
- Tablo: Gelecek 30 gün tahmin detayı
