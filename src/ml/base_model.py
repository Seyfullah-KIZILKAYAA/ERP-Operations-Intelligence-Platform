"""ML modelleri için soyut arayüz."""

from abc import ABC, abstractmethod

import pandas as pd


class BaseMLModel(ABC):
    @abstractmethod
    def train(self, data: pd.DataFrame) -> dict:
        """Modeli eğit. Metrik sözlüğü döndür."""
        ...

    @abstractmethod
    def predict(self, data: pd.DataFrame = None) -> pd.DataFrame:
        """Tahmin yap. Sonuç DataFrame döndür."""
        ...

    @abstractmethod
    def save(self, path: str) -> None:
        """Eğitilmiş modeli diske kaydet."""
        ...

    @abstractmethod
    def load(self, path: str) -> None:
        """Kaydedilmiş modeli yükle."""
        ...
