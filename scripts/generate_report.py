"""AI rapor üret."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.logging_config import setup_logging
from config.settings import Settings
from src.database.engine import get_session
from src.narrative.report_generator import ReportGenerator

setup_logging()


def main():
    settings = Settings()

    if not settings.groq_api_key:
        print("HATA: GROQ_API_KEY .env dosyasında tanımlı değil!")
        print("console.groq.com adresinden API key alın.")
        sys.exit(1)

    report_type = sys.argv[1] if len(sys.argv) > 1 else "daily"

    with get_session(settings) as session:
        generator = ReportGenerator(session, settings)

        if report_type == "daily":
            result = generator.generate_daily_report()
        elif report_type == "anomaly":
            result = generator.generate_anomaly_report()
        elif report_type == "forecast":
            result = generator.generate_forecast_report()
        elif report_type == "segment":
            result = generator.generate_segment_report()
        else:
            print(f"Kullanım: python generate_report.py [daily|anomaly|forecast|segment]")
            sys.exit(1)

        print(f"\n{'='*60}")
        print(f"AI RAPOR ({report_type.upper()})")
        print(f"Model: {result.model_used}")
        print(f"Token: {result.total_tokens}")
        print(f"{'='*60}\n")
        print(result.content)


if __name__ == "__main__":
    main()
