"""Logo-uyumlu müşteri/cari hesap verisi üretimi (LG_XXX_CLCARD)."""

import random

import pandas as pd
from faker import Faker

from src.utils.turkish_utils import TURKISH_CITIES, CITY_WEIGHTS, TURKISH_DISTRICTS, SECTOR_CODES


class CustomerGenerator:
    def __init__(self, seed: int = 42, num_records: int = 200):
        self.fake = Faker("tr_TR")
        Faker.seed(seed)
        random.seed(seed)
        self.num_records = num_records

    def generate(self) -> pd.DataFrame:
        records = []
        sectors = list(SECTOR_CODES.keys())

        for i in range(1, self.num_records + 1):
            # 0=Alıcı, 1=Satıcı, 2=İkisi — gerçekçi dağılım
            account_type = random.choices([0, 1, 2], weights=[60, 30, 10])[0]
            sector = random.choice(sectors)
            city = random.choices(TURKISH_CITIES, weights=CITY_WEIGHTS, k=1)[0]

            # Cari hesap kodu: 120=Alıcı, 320=Satıcı (Logo muhasebe planı)
            prefix = "120" if account_type in (0, 2) else "320"
            code = f"{prefix}.{sector}.{i:04d}"

            # Kredi limiti müşteri tipine göre
            if account_type == 1:
                credit = round(random.uniform(50_000, 1_000_000), 2)
            else:
                credit = round(random.uniform(5_000, 300_000), 2)

            districts = TURKISH_DISTRICTS.get(city, ["Merkez"])

            records.append({
                "logo_logical_ref": i,
                "code": code,
                "title": f"{self.fake.company()} {SECTOR_CODES[sector]}",
                "tax_office": f"{city} Vergi Dairesi",
                "tax_number": self.fake.numerify("##########"),
                "tc_identity": None if random.random() > 0.3 else self.fake.numerify("###########"),
                "account_type": account_type,
                "city": city,
                "district": random.choice(districts),
                "address": self.fake.address(),
                "phone": self.fake.phone_number(),
                "email": self.fake.unique.company_email(),
                "contact_name": self.fake.name(),
                "credit_limit": credit,
                "special_code": sector,
                "group_code": f"G{random.randint(1, 5):02d}",
                "is_active": random.random() > 0.05,
            })

        return pd.DataFrame(records)
