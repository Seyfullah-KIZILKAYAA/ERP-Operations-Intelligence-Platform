.PHONY: setup db seed etl train api test clean

# PostgreSQL'i Docker ile başlat
db:
	docker-compose up -d db

# Proje bağımlılıklarını kur
setup:
	pip install -e ".[dev]"

# Veritabanı tablolarını oluştur
migrate:
	alembic upgrade head

# Faker ile test verisi üret
seed:
	python scripts/seed_database.py

# ETL pipeline'ı çalıştır
etl:
	python scripts/run_etl.py

# ML modellerini eğit
train:
	python scripts/train_models.py

# AI rapor üret
report:
	python scripts/generate_report.py

# FastAPI sunucusunu başlat
api:
	uvicorn src.api.main:create_app --host 0.0.0.0 --port 8000 --factory --reload

# Testleri çalıştır
test:
	pytest tests/ -v

# Tüm akışı çalıştır: migrate → seed → etl → train → api
all: migrate seed etl train api

# Temizlik
clean:
	docker-compose down -v
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
