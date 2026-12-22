"""outputs/ klasörünü okuyan saf fonksiyonlar. SAHİBİ: Selami.

Streamlit'e bağımlı değil (ileride mobil/API katmanına taşınabilir).
Arayüz HESAP YAPMAZ, sadece buradaki hazır sonuçları okur.
Dosya yoksa None döner; sayfa boş durum gösterir, çökmez.
"""
from pathlib import Path

import pandas as pd

from src.graph import club_graph
from src.paths import DATA, OUTPUTS, data_dir, load_inputs

# Dosya -> sahibi. Sayfalar eksik dosyada "kimin işi" yazabilsin diye.
OUTPUT_OWNERS = {
    "pagerank.csv": "Muhammet", "pagerank_value.csv": "Muhammet",
    "communities.csv": "Selami", "betweenness.csv": "Selami", "community_seeds.csv": "Selami",
    "community_league.csv": "Selami", "community_scores.csv": "Selami", "findings.csv": "Selami",
    "divrank.csv": "Yunus", "stats.csv": "Yunus", "degrees.csv": "Yunus", "diversity.csv": "Yunus",
    "embeddings.csv": "Yunus", "embeddings_2d.csv": "Yunus",
    "simrank.csv": "Batuhan", "simrank_compare.csv": "Batuhan", "predictions.csv": "Batuhan",
    "model_scores.csv": "Batuhan", "feature_importance.csv": "Batuhan",
}

INDEXED = {"simrank.csv", "embeddings.csv", "community_league.csv"}


def read_output(name: str, folder: Path = OUTPUTS) -> pd.DataFrame | None:
    path = folder / name
    if not path.exists():
        return None
    return pd.read_csv(path, index_col=0 if name in INDEXED else None)


def finding(page: str, folder: Path = OUTPUTS) -> str | None:
    """Sayfanın sonuç cümlesi (src/findings.py üretir). Yoksa None."""
    df = read_output("findings.csv", folder)
    if df is None or page not in set(df["page"]):
        return None
    return str(df.loc[df["page"] == page, "text"].iloc[0])


def fee_label() -> str:
    """Gerçek veri milyon €, örnek veri milyon £."""
    return "Bonservis (M€)" if data_dir() == DATA / "processed" else "Bonservis (M£)"


def inputs():
    transfers, clubs = load_inputs()
    return transfers, clubs, club_graph(transfers, clubs)


def club_profile(club: str) -> dict:
    """Kulüp Kartı için dört kişinin sonucunu tek sözlükte toplar."""
    def rank(df, col):
        if df is None or club not in set(df["club"]):
            return None
        return int(df[col].rank(ascending=False, method="min")[df["club"] == club].iloc[0])

    pr, dr, bt = read_output("pagerank.csv"), read_output("divrank.csv"), read_output("betweenness.csv")
    com, sim, pred = read_output("communities.csv"), read_output("simrank.csv"), read_output("predictions.csv")

    group = None
    if com is not None and club in set(com["club"]):
        group = int(com.loc[com["club"] == club, "community"].iloc[0])

    similar = None
    if sim is not None and club in sim.index:
        similar = sim.loc[club].drop(club).nlargest(3)

    likely = None
    if pred is not None:
        m = pred[(pred["a"] == club) | (pred["b"] == club)].nlargest(3, "probability")
        likely = [(b if a == club else a, p) for a, b, p in m[["a", "b", "probability"]].itertuples(index=False)]

    return {
        "power": rank(pr, "pagerank_count"),
        "seller": rank(pr, "reverse_pagerank"),
        "diversity": rank(dr, "divrank"),
        "bridge": rank(bt, "betweenness"),
        "group": group,
        "similar": similar,
        "likely": likely,
    }
