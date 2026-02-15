from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    """ERPO platform yapılandırması. Tüm değerler .env dosyasından okunur."""

    # Data Source Selection
    data_source: Literal["faker", "logo", "csv"] = "faker"

    # PostgreSQL
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "erpo_db"
    db_user: str = "erpo_user"
    db_password: str = "erpo_secret"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    # Logo Tiger/Go Connection
    logo_host: str = "localhost"
    logo_port: int = 32001
    logo_username: str = ""
    logo_password: str = ""
    logo_company_number: int = 1
    logo_period_number: int = 1

    # Faker Settings
    faker_num_customers: int = 200
    faker_num_items: int = 150
    faker_num_orders: int = 2000
    faker_num_invoices: int = 1500
    faker_seed: int = 42

    # ML Settings
    forecast_horizon_days: int = 90
    anomaly_contamination: float = 0.05
    rfm_n_clusters: int = 5

    # Groq API
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }
