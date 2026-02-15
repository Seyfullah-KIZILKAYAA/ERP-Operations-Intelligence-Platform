"""Groq AI rapor üretimi için Türkçe prompt şablonları."""

SYSTEM_PROMPT = """Sen kıdemli bir ERP operasyon analistisin. Logo Tiger/Go ERP sistemi
analiz verilerini değerlendirip yöneticiler için özlü, eyleme yönelik Türkçe raporlar
yazıyorsun. Her zaman somut sayılar kullan, net öneri ver.
Maksimum 4 paragraf. Teknik jargon kullanma. Yönetici perspektifinden yaz."""

DAILY_REPORT_TEMPLATE = """
## Günlük Operasyon Verileri

- Tarih: {date}
- Toplam Gelir: {total_revenue:,.2f} TL
- Fatura Sayısı: {invoice_count}
- Ortalama Fatura Tutarı: {avg_invoice:,.2f} TL
- Aktif Müşteri: {active_customers}
- Tespit Edilen Anomali: {anomaly_count}

## Son 7 Günlük Trend
{weekly_trend}

## Aktif Anomaliler
{anomaly_details}

## Tahmin (Önümüzdeki 7 Gün)
{forecast_summary}

Bu verilere dayanarak:
1. Yönetici Özeti (2-3 cümle)
2. Gelir Analizi
3. Dikkat Gerektiren Konular
4. Önerilecek Aksiyonlar

başlıkları altında Türkçe bir yönetici raporu yaz.
Başlık: 'ERPO Günlük Operasyon Raporu — {date}'
"""

ANOMALY_REPORT_TEMPLATE = """
## Anomali Analiz Verileri

- Toplam Anomali Sayısı: {total_anomalies}
- Anomali Oranı: %{anomaly_rate:.1f}
- Toplam Riskli Tutar: {total_risk:,.2f} TL
- İncelenmemiş Anomali: {unreviewed}

## En Riskli 5 İşlem
{top_anomalies}

Bu anomali verilerini analiz edip:
1. Genel Değerlendirme
2. En Yüksek Riskli İşlemlerin Yorumu
3. Olası Nedenler
4. Önerilen Aksiyonlar

başlıkları altında Türkçe rapor yaz.
Başlık: 'ERPO Anomali Raporu'
"""

FORECAST_REPORT_TEMPLATE = """
## Tahmin Verileri

- Tahmin Modeli: Prophet
- Tahmin Ufku: {horizon} gün
- MAE (Ortalama Mutlak Hata): {mae:,.2f} TL
- MAPE: %{mape:.1f}

## Önümüzdeki {horizon} Günlük Tahmin
{forecast_data}

Bu tahmin verilerini değerlendir ve:
1. Tahmin Özeti
2. Trend Analizi (artış/düşüş beklentisi)
3. İş Planlama Önerileri
4. Risk Faktörleri

başlıkları altında Türkçe yönetici raporu yaz.
Başlık: 'ERPO Satış Tahmin Raporu'
"""

SEGMENT_REPORT_TEMPLATE = """
## Müşteri Segmentasyon Verileri

- Toplam Müşteri: {total_customers}
- Segment Sayısı: {n_segments}
- Silhouette Score: {silhouette:.3f}

## Segment Dağılımı
{segment_distribution}

Bu segmentasyon verilerini değerlendir ve:
1. Genel Müşteri Profili
2. Her Segment İçin Strateji Önerisi
3. Kaybedilme Riski Olan Müşteriler
4. Büyüme Fırsatları

başlıkları altında Türkçe yönetici raporu yaz.
Başlık: 'ERPO Müşteri Segmentasyon Raporu'
"""
