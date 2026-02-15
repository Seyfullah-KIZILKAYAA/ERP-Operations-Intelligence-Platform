"""Logo-uyumlu stok/ürün kartı verisi üretimi (LG_XXX_ITEMS)."""

import random

import pandas as pd
from faker import Faker

from src.domain.enums import PRODUCT_CATEGORIES


class ProductGenerator:
    UNITS = ["AD", "KG", "MT", "LT", "PK", "KL", "M2", "M3"]
    UNIT_WEIGHTS = [40, 15, 10, 10, 8, 7, 5, 5]

    GROUP_CODES = ["A01", "A02", "A03", "B01", "B02", "B03", "C01", "C02"]

    def __init__(self, seed: int = 42, num_records: int = 150):
        self.fake = Faker("tr_TR")
        Faker.seed(seed)
        random.seed(seed)
        self.num_records = num_records

    def generate(self) -> pd.DataFrame:
        records = []
        for i in range(1, self.num_records + 1):
            category = random.choice(PRODUCT_CATEGORIES)
            unit = random.choices(self.UNITS, weights=self.UNIT_WEIGHTS, k=1)[0]

            # Fiyat aralığı kategoriye göre
            price_ranges = {
                "Elektronik": (50, 15_000),
                "Gıda": (5, 500),
                "Tekstil": (20, 2_000),
                "İnşaat Malzemesi": (10, 5_000),
                "Otomotiv Yedek Parça": (25, 8_000),
                "Kimyasal Ürün": (15, 3_000),
                "Makina Parça": (100, 25_000),
                "Ofis Malzemesi": (5, 1_000),
                "Ambalaj": (1, 200),
                "Hammadde": (10, 2_000),
            }
            low, high = price_ranges.get(category, (10, 1000))
            avg_cost = round(random.uniform(low, high), 4)

            # KDV oranı
            vat = random.choices([1, 10, 20], weights=[5, 15, 80], k=1)[0]

            records.append({
                "logo_logical_ref": i,
                "code": f"STK.{category[:3].upper()}.{i:04d}",
                "name": f"{category} - {self.fake.bs().title()[:50]}",
                "auxiliary_code": f"YK{random.randint(100, 999)}",
                "group_code": random.choice(self.GROUP_CODES),
                "producer_code": f"UR{random.randint(1000, 9999)}",
                "primary_unit": unit,
                "vat_rate": vat,
                "category": category,
                "min_stock_level": round(random.uniform(10, 100), 3),
                "max_stock_level": round(random.uniform(500, 5000), 3),
                "avg_cost": avg_cost,
                "is_active": random.random() > 0.03,
            })

        return pd.DataFrame(records)
