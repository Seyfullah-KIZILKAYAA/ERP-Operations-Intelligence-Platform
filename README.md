# ERPO — ERP Operations Intelligence Platform

> Logo Tiger/Go ERP entegrasyonlu, ML-powered analitik ve AI rapor platformu

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.103+-green.svg)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue.svg)](https://postgresql.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Problem

ERP sistemlerinde biriken operasyonel veri genellikle sadece raporlama amacıyla kullanılır. ERPO, Logo Tiger/Go ERP verilerini **makine öğrenmesi** ile analiz ederek proaktif iş kararlarını destekler.

## Mimari

```
┌────────────────────────────────────┐
│  K4 — AI Narrative (FastAPI+Groq)  │
├────────────────────────────────────┤
│  K3 — BI Dashboard (Power BI)     │
├────────────────────────────────────┤
│  K2 — ML Engine                   │
│  Prophet · Isolation Forest · K-Means │
├────────────────────────────────────┤
│  K1 — Data Pipeline (ETL)         │
├────────────────────────────────────┤
│  Adapter Layer                     │
│  Faker (dev) ⟷ Logo REST API     │
└────────────────────────────────────┘
          ↕ PostgreSQL
```

## Tech Stack

| Teknoloji | Kullanım |
|-----------|----------|
| Python 3.10+ | Ana dil |
| PostgreSQL 16 | Veritabanı |
| SQLAlchemy 2.x | ORM |
| Faker (tr_TR) | Logo-uyumlu test verisi |
| Prophet | Satış tahmini |
| Scikit-learn | Isolation Forest + K-Means |
| FastAPI | REST API |
| Groq (Llama 3.3) | AI rapor üretimi |
| Power BI | Dashboard |
| Docker | Geliştirme ortamı |

## ML Modelleri

| Model | Algoritma | Metrik | Açıklama |
|-------|-----------|--------|----------|
| Satış Tahmini | Prophet | MAE, MAPE | Günlük gelir tahmini, Türk tatilleri dahil |
| Anomali Tespiti | Isolation Forest | Precision, Recall | Fatura bazlı 6 feature ile anomali skoru |
| Müşteri Segmentasyonu | K-Means (RFM) | Silhouette Score | 5 segment: Champions → Hibernating |

## Kurulum

```bash
# 1. Repoyu klonla
git clone https://github.com/KULLANICI_ADIN/erpo.git
cd erpo

# 2. Virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# 3. Bağımlılıkları kur
pip install -e ".[dev]"

# 4. .env dosyasını oluştur
cp .env.example .env
# .env dosyasını düzenle (DB şifresi, Groq API key)

# 5. PostgreSQL başlat (Docker)
docker-compose up -d db

# 6. Tabloları oluştur + veriyi yükle
python scripts/seed_database.py  # veya: make seed

# 7. ML modellerini eğit
python scripts/train_models.py   # veya: make train

# 8. API'yi başlat
uvicorn src.api.main:create_app --factory --reload
# Swagger UI: http://localhost:8000/api/docs
```

## API Endpoints

| Method | URL | Açıklama |
|--------|-----|----------|
| GET | `/api/v1/health` | Sistem sağlık kontrolü |
| GET | `/api/v1/dashboard/kpi-summary` | Executive KPI'lar |
| GET | `/api/v1/dashboard/revenue-trend` | Aylık gelir trendi |
| GET | `/api/v1/dashboard/top-customers` | Top N müşteri |
| GET | `/api/v1/forecasts/revenue` | Satış tahminleri |
| POST | `/api/v1/forecasts/train` | Modeli yeniden eğit |
| GET | `/api/v1/anomalies/recent` | Son anomaliler |
| POST | `/api/v1/anomalies/predict` | Canlı anomali skoru |
| GET | `/api/v1/segments/overview` | Segment dağılımı |
| POST | `/api/v1/narrative/daily-report` | AI günlük rapor |
| POST | `/api/v1/pipeline/run-full` | Tam ETL sync |

## Logo Tiger/Go Entegrasyonu

Proje, **Adapter Pattern** ile Logo ERP'ye bağlanır:

- `DATA_SOURCE=faker` → Geliştirme (Logo gerektirmez)
- `DATA_SOURCE=logo` → Üretim (Logo REST API)

Logo tablo eşlemeleri: `erp_customers` ↔ `LG_XXX_CLCARD`, `erp_invoices` ↔ `LG_XXX_INVOICE`, vb.

## Roadmap

- [ ] Streamlit dashboard alternatifi
- [ ] Apache Airflow ile ETL scheduling
- [ ] Logo Go doğrudan SQL Server bağlantısı
- [ ] E-posta ile otomatik rapor gönderimi
- [ ] Çoklu firma desteği

---

**Geliştirici:** Seyfullah KIZILKAYA
