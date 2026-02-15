"""Test fixtures ve paylaşılan yapılandırma."""

import sys
import os

import pytest

# Proje kökünü Python path'e ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import Settings


@pytest.fixture
def settings():
    """Test için yapılandırma."""
    return Settings(
        data_source="faker",
        db_host="localhost",
        db_port=5432,
        db_name="erpo_test_db",
        db_user="erpo_user",
        db_password="erpo_secret",
        faker_num_customers=20,
        faker_num_items=15,
        faker_num_orders=50,
        faker_num_invoices=40,
        faker_seed=42,
    )


@pytest.fixture
def faker_data(settings):
    """Küçük ölçekli test verisi üret."""
    from src.generators.seed_orchestrator import SeedOrchestrator
    orchestrator = SeedOrchestrator(settings)
    return orchestrator.generate_all()
