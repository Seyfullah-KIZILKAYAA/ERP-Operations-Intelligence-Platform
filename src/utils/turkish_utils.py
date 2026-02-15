"""Türkçe lokalizasyon yardımcıları."""

TURKISH_CITIES = [
    "İstanbul", "Ankara", "İzmir", "Bursa", "Antalya", "Adana",
    "Konya", "Gaziantep", "Mersin", "Kayseri", "Eskişehir",
    "Diyarbakır", "Samsun", "Denizli", "Trabzon", "Manisa",
    "Sakarya", "Malatya", "Balıkesir", "Şanlıurfa",
]

# İstanbul ağırlıklı dağılım (gerçekçi)
CITY_WEIGHTS = [
    25, 12, 10, 6, 5, 4, 4, 4, 3, 3,
    3, 2, 2, 2, 2, 2, 2, 2, 2, 2,
]

TURKISH_DISTRICTS = {
    "İstanbul": ["Kadıköy", "Beşiktaş", "Şişli", "Ataşehir", "Üsküdar", "Bakırköy", "Beyoğlu", "Sarıyer"],
    "Ankara": ["Çankaya", "Keçiören", "Yenimahalle", "Etimesgut", "Mamak"],
    "İzmir": ["Bornova", "Konak", "Karşıyaka", "Bayraklı", "Buca"],
    "Bursa": ["Nilüfer", "Osmangazi", "Yıldırım"],
    "Antalya": ["Muratpaşa", "Konyaaltı", "Kepez"],
}

SECTOR_CODES = {
    "GIDA": "Gıda Sanayi",
    "TEKST": "Tekstil",
    "INSAAT": "İnşaat Malzemeleri",
    "ELEK": "Elektronik",
    "OTOM": "Otomotiv Yedek Parça",
    "KIMYA": "Kimya ve Boya",
    "MAKINA": "Makina İmalat",
    "AMBALAJ": "Ambalaj",
    "OFIS": "Ofis Malzemesi",
}
