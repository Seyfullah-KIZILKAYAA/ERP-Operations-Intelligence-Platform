"""K-Means + RFM ile müşteri segmentasyonu modeli."""

import logging
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from src.ml.base_model import BaseMLModel

logger = logging.getLogger(__name__)


class CustomerSegmenter(BaseMLModel):
    """RFM bazlı K-Means müşteri segmentasyonu.

    Segments:
    - Champions: Düşük recency, yüksek frequency + monetary
    - Loyal Customers: Yüksek frequency + monetary
    - Potential Loyalists: Düşük recency, orta frequency
    - At Risk: Yüksek recency, daha önce yüksek frequency
    - Hibernating: Çok yüksek recency, düşük frequency
    """

    SEGMENT_LABELS = {
        0: "Champions",
        1: "Loyal Customers",
        2: "Potential Loyalists",
        3: "At Risk",
        4: "Hibernating",
    }

    def __init__(self, n_clusters: int = 5):
        self.n_clusters = n_clusters
        self.model = None
        self.scaler = StandardScaler()

    def train(self, data: pd.DataFrame) -> dict:
        """RFM verileri üzerinde K-Means eğit."""
        logger.info("K-Means segmentasyonu eğitiliyor (%d müşteri)...", len(data))

        features = ["recency_days", "frequency", "monetary"]
        X = data[features].values
        X_scaled = self.scaler.fit_transform(X)

        # Elbow method — en iyi K'yı bul
        inertias = {}
        silhouettes = {}
        for k in range(2, min(11, len(data))):
            km = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = km.fit_predict(X_scaled)
            inertias[k] = float(km.inertia_)
            silhouettes[k] = float(silhouette_score(X_scaled, labels))

        # Optimal K ile eğit
        self.model = KMeans(
            n_clusters=self.n_clusters,
            random_state=42,
            n_init=10,
        )
        self.model.fit(X_scaled)

        sil_score = silhouette_score(X_scaled, self.model.labels_)

        metrics = {
            "n_clusters": self.n_clusters,
            "silhouette_score": round(float(sil_score), 4),
            "inertia": round(float(self.model.inertia_), 2),
            "cluster_sizes": pd.Series(self.model.labels_).value_counts().to_dict(),
            "elbow_data": inertias,
            "silhouette_data": silhouettes,
        }
        logger.info(
            "K-Means tamamlandı. K=%d, Silhouette=%.4f",
            self.n_clusters, sil_score,
        )
        return metrics

    def predict(self, data: pd.DataFrame = None) -> pd.DataFrame:
        """Müşterilere segment ata."""
        features = ["recency_days", "frequency", "monetary"]
        X = data[features].values
        X_scaled = self.scaler.transform(X)

        data = data.copy()
        data["segment_id"] = self.model.predict(X_scaled)

        # Centroid analizi ile segment etiketleme
        centroids = pd.DataFrame(
            self.scaler.inverse_transform(self.model.cluster_centers_),
            columns=features,
        )

        # Recency'ye göre sırala (düşük recency = iyi)
        centroid_order = centroids.sort_values("recency_days").index.tolist()
        label_map = {}
        labels = list(self.SEGMENT_LABELS.values())
        for i, cluster_id in enumerate(centroid_order):
            if i < len(labels):
                label_map[cluster_id] = labels[i]
            else:
                label_map[cluster_id] = f"Segment {cluster_id}"

        data["segment_label"] = data["segment_id"].map(label_map)

        logger.info("Segmentasyon tamamlandı:")
        for seg_id, label in label_map.items():
            count = (data["segment_id"] == seg_id).sum()
            logger.info("  %s: %d müşteri", label, count)

        return data

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump({"model": self.model, "scaler": self.scaler}, path)
        logger.info("Segmentation model kaydedildi: %s", path)

    def load(self, path: str) -> None:
        data = joblib.load(path)
        self.model = data["model"]
        self.scaler = data["scaler"]
        logger.info("Segmentation model yüklendi: %s", path)
