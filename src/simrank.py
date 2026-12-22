"""SAHİBİ: Batuhan — SimRank. Çıktı: outputs/simrank.csv"""
import networkx as nx
import pandas as pd

def simrank_table(G: nx.DiGraph, c: float = 0.8) -> pd.DataFrame:
    s = nx.simrank_similarity(G, importance_factor=c)
    return pd.DataFrame(s).rename_axis("club")

def most_similar(sim: pd.DataFrame, club: str, k: int = 3) -> pd.Series:
    return sim.loc[club].drop(club).nlargest(k)
