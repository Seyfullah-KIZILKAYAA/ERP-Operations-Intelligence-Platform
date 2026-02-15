"""ML modellerini egit."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.logging_config import setup_logging
from config.settings import Settings
from src.database.engine import get_session
from src.ml.trainer import ModelTrainer

setup_logging()


def main():
    settings = Settings()
    with get_session(settings) as session:
        trainer = ModelTrainer(session, settings)
        results = trainer.train_all()

        print("\n=== ML EGITIM SONUCLARI ===")
        for model_name, result in results.items():
            status = result.get("status", "unknown")
            metrics = result.get("metrics", {})
            print(f"\n{model_name}:")
            print(f"  Durum: {status}")
            if metrics:
                for k, v in metrics.items():
                    print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
