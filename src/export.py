"""SAHİBİ: Yunus — ağları Gephi'de açılacak .gexf dosyalarına yazar. Çıktı: outputs/gephi/*.gexf

Dosyalarda renk (lig), boyut (PageRank) ve konum hazır gelir; Gephi'de açınca doğrudan okunur.
Gephi'de yeniden dizmek için: Layout → ForceAtlas 2.
"""
from pathlib import Path

import networkx as nx

from app.core.theme import LEAGUE_COLORS, MUTED, NODE_COLORS


def _viz(color: str, size: float, xy) -> dict:
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return {"color": {"r": r, "g": g, "b": b, "a": 1.0}, "size": float(size),
            "position": {"x": float(xy[0]) * 1000, "y": float(xy[1]) * 1000, "z": 0.0}}


def club_gexf(G: nx.DiGraph, path: Path, scores: dict | None = None, seed: int = 42) -> None:
    """Yönlü kulüp ağı. scores: {sütun: {kulüp: değer}} Gephi'nin veri tablosuna eklenir."""
    pr = nx.pagerank(G, weight="count")
    pos = nx.spring_layout(nx.Graph(G), k=2.2 / len(G) ** 0.5, weight="count", seed=seed)
    top = max(pr.values())
    X = nx.DiGraph()
    for n, d in G.nodes(data=True):
        league = d["league"] if isinstance(d["league"], str) else "Bilinmiyor"
        extra = {k: v[n] for k, v in (scores or {}).items() if n in v}
        X.add_node(n, label=n, league=league, pagerank=pr[n], **extra,
                   viz=_viz(LEAGUE_COLORS.get(league, MUTED), 8 + 40 * pr[n] / top, pos[n]))
    for a, b, d in G.edges(data=True):
        X.add_edge(a, b, weight=float(d["count"]), fee=float(d["fee"]))
    nx.write_gexf(X, path)


def hetero_gexf(H: nx.MultiDiGraph, path: Path, seed: int = 42) -> None:
    """Dört düğüm türlü ağ. type sütunu ile Gephi'de filtrelenir / renklendirilir."""
    size = {"country": 26, "league": 30, "club": 16, "player": 4}
    names = {n: f"{n[0]}:{n[1]}" for n in H}
    pos = nx.spring_layout(nx.Graph(H), k=1.6 / len(H) ** 0.5, iterations=60, seed=seed)
    X = nx.MultiDiGraph()
    for n in H:
        X.add_node(names[n], label=n[1], type=n[0], viz=_viz(NODE_COLORS[n[0]], size[n[0]], pos[n]))
    for a, b, d in H.edges(data=True):
        X.add_edge(names[a], names[b], kind=d["type"], season=d.get("season", ""))
    nx.write_gexf(X, path)
