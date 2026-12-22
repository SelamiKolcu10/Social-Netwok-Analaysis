"""Ortak test verisi. Testler data/sample üzerinde çalışır, gerçek veriye dokunmaz."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SAMPLE = ROOT / "data" / "sample"


@pytest.fixture(scope="session")
def sample():
    from src.graph import club_graph, undirected
    t = pd.read_csv(SAMPLE / "transfers_clean.csv")
    c = pd.read_csv(SAMPLE / "clubs.csv")
    G = club_graph(t, c)
    return t, c, G, undirected(G)


@pytest.fixture(scope="session")
def multi_season(sample):
    """Örnek transferleri 5 sezona dağıtır (tahmin hattını denemek için yapay veri)."""
    t, c, _, _ = sample
    seasons = ["21/22", "22/23", "23/24", "24/25", "25/26"]
    rows = []
    for i, s in enumerate(seasons):
        part = t.sample(frac=0.7, random_state=i).assign(season=s)
        rows.append(part)
    return pd.concat(rows, ignore_index=True), c
