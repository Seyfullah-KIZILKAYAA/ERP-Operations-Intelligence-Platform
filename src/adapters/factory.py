"""Yapılandırmaya göre uygun adaptörü oluşturur."""

from config.settings import Settings
from src.adapters.base import ErpDataSource


class DataSourceFactory:
    @staticmethod
    def create(settings: Settings = None) -> ErpDataSource:
        settings = settings or Settings()

        match settings.data_source:
            case "faker":
                from src.adapters.faker_adapter import FakerDataSource
                return FakerDataSource(settings)
            case "logo":
                from src.adapters.logo_adapter import LogoApiDataSource
                return LogoApiDataSource(settings)
            case _:
                raise ValueError(
                    f"Bilinmeyen veri kaynağı: {settings.data_source}. "
                    f"Geçerli seçenekler: faker, logo"
                )
