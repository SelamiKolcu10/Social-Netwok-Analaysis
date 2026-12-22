"""SAHİBİ: Batuhan — SimRank. Çıktı: outputs/simrank.csv"""
import networkx as nx
import pandas as pd

def simrank_table(G: nx.DiGraph, c: float = 0.8) -> pd.DataFrame:
    s = nx.simrank_similarity(G, importance_factor=c)
    return pd.DataFrame(s).rename_axis("club")

def most_similar(sim: pd.DataFrame, club: str, k: int = 3) -> pd.Series:
    return sim.loc[club].drop(club).nlargest(k)


def player_club_simrank(transfers: pd.DataFrame, c: float = 0.8) -> pd.DataFrame:
    """Öneriyle uyum: yönsüz oyuncu–kulüp ağında SimRank, sadece kulüp satırları/sütunları."""
    B = nx.Graph()
    for r in transfers.itertuples():
        B.add_edge(("player", r.player), ("club", r.from_club))
        B.add_edge(("player", r.player), ("club", r.to_club))
    s = nx.simrank_similarity(B, importance_factor=c)
    clubs = sorted(n for n in B if n[0] == "club")
    return pd.DataFrame({a[1]: {b[1]: s[a][b] for b in clubs} for a in clubs}).rename_axis("club")


def compare(club_sim: pd.DataFrame, player_sim: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Kulüp çiftlerinde iki SimRank'i yan yana koyar; Spearman uyumunu döndürür."""
    from scipy.stats import spearmanr
    names = sorted(set(club_sim.index) & set(player_sim.index))
    rows = [{"a": a, "b": b, "club_simrank": club_sim.loc[a, b], "player_simrank": player_sim.loc[a, b]}
            for i, a in enumerate(names) for b in names[i + 1:]]
    df = pd.DataFrame(rows).sort_values("club_simrank", ascending=False, ignore_index=True)
    return df, float(spearmanr(df["club_simrank"], df["player_simrank"])[0])
