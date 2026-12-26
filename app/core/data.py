"""outputs/ klasörünü okuyan saf fonksiyonlar. SAHİBİ: Selami.

Streamlit'e bağımlı değil (ileride mobil/API katmanına taşınabilir).
Arayüz HESAP YAPMAZ, sadece buradaki hazır sonuçları okur.
Dosya yoksa None döner; sayfa boş durum gösterir, çökmez.
"""
from pathlib import Path

import pandas as pd

from src.graph import club_graph
from src.paths import DATA, OUTPUTS, data_dir, load_inputs, load_nationality

# Dosya -> sahibi. Sayfalar eksik dosyada "kimin işi" yazabilsin diye.
OUTPUT_OWNERS = {
    "pagerank.csv": "Muhammet", "pagerank_value.csv": "Muhammet",
    "communities.csv": "Selami", "betweenness.csv": "Selami", "community_seeds.csv": "Selami",
    "community_league.csv": "Selami", "community_scores.csv": "Selami", "findings.csv": "Selami",
    "divrank.csv": "Yunus", "stats.csv": "Yunus", "degrees.csv": "Yunus", "diversity.csv": "Yunus",
    "embeddings.csv": "Yunus", "embeddings_2d.csv": "Yunus",
    "degree_distribution.csv": "Yunus", "season_scores.csv": "Selami", "season_stats.csv": "Selami",
    "hetero_stats.csv": "Muhammet", "nationality.csv": "Muhammet", "views.csv": "Muhammet",
    "views_compare.csv": "Muhammet", "wide_stats.csv": "Muhammet", "wide_scores.csv": "Muhammet",
    "player_simrank.csv": "Batuhan", "simrank.csv": "Batuhan", "simrank_compare.csv": "Batuhan", "predictions.csv": "Batuhan",
    "model_scores.csv": "Batuhan", "feature_importance.csv": "Batuhan",
}

INDEXED = {"simrank.csv", "player_simrank.csv", "embeddings.csv", "community_league.csv"}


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


def inputs(season: str | None = None):
    """season verilirse yalnız o sezonun transferleri ve ağı."""
    transfers, clubs = load_inputs()
    if season:
        transfers = transfers[transfers["season"] == season]
    return transfers, clubs, club_graph(transfers, clubs)


def seasons() -> list[str]:
    return sorted(load_inputs()[0]["season"].unique())


def nationality() -> dict:
    return load_nationality()


def scores(name: str, season: str | None = None) -> pd.DataFrame | None:
    """Ölçü tablosu: sezon seçilmediyse outputs/<name>, seçildiyse season_scores.csv'nin o sezonu
    (sütun adları aynıdır, sayfa farkı bilmez)."""
    if not season:
        return read_output(name)
    df = read_output("season_scores.csv")
    if df is None:
        return None
    return df[df["season"] == season].drop(columns="season").reset_index(drop=True)


def gephi_files() -> list[Path]:
    return sorted((OUTPUTS / "gephi").glob("*.gexf"))


def club_profile(club: str, season: str | None = None) -> dict:
    """Kulüp Kartı için dört kişinin sonucunu tek sözlükte toplar.
    Benzerlik ve tahmin her zaman beş sezonun tamamından gelir."""
    def rank(df, col):
        if df is None or club not in set(df["club"]):
            return None
        return int(df[col].rank(ascending=False, method="min")[df["club"] == club].iloc[0])

    pr, dr, bt = (scores(f, season) for f in ("pagerank.csv", "divrank.csv", "betweenness.csv"))
    com, sim, pred = scores("communities.csv", season), read_output("simrank.csv"), read_output("predictions.csv")

    group = None
    if com is not None and club in set(com["club"]):
        group = int(com.loc[com["club"] == club, "community"].iloc[0])
        group = None if group < 0 else group       # -1: o sezon bağlantısı yok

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
