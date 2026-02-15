"""ML model kayıt ve yükleme yönetimi."""

import logging
import os
from datetime import datetime

from src.ml.base_model import BaseMLModel

logger = logging.getLogger(__name__)

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "models")


def get_model_path(model_name: str, version: str = None) -> str:
    """Model dosya yolunu döndür."""
    version = version or datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(MODELS_DIR, model_name, f"{model_name}_v{version}.pkl")


def get_latest_model_path(model_name: str) -> str:
    """En son eğitilmiş modelin yolunu döndür."""
    model_dir = os.path.join(MODELS_DIR, model_name)
    if not os.path.exists(model_dir):
        return None

    files = [f for f in os.listdir(model_dir) if f.endswith(".pkl")]
    if not files:
        return None

    files.sort()
    return os.path.join(model_dir, files[-1])


def save_model(model: BaseMLModel, model_name: str, version: str = None) -> str:
    """Modeli diske kaydet ve yolunu döndür."""
    path = get_model_path(model_name, version)
    model.save(path)
    return path


def load_model(model: BaseMLModel, model_name: str) -> bool:
    """En son modeli yükle. Başarılıysa True döner."""
    path = get_latest_model_path(model_name)
    if path is None:
        logger.warning("Model bulunamadı: %s", model_name)
        return False
    model.load(path)
    return True
