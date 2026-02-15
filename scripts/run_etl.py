"""ETL pipeline'ı çalıştır."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.logging_config import setup_logging
from config.settings import Settings
from src.database.engine import create_all_tables
from src.pipeline.etl_runner import ETLRunner

setup_logging()


def main():
    settings = Settings()
    create_all_tables(settings)

    runner = ETLRunner(settings)

    mode = sys.argv[1] if len(sys.argv) > 1 else "full"

    if mode == "full":
        runner.run_full_sync()
    elif mode == "incremental":
        runner.run_incremental()
    else:
        print(f"Kullanım: python run_etl.py [full|incremental]")
        sys.exit(1)


if __name__ == "__main__":
    main()
