"""Heterojen ağ, sezon sonuçları, derece dağılımı, Gephi dosyaları ve yeni bağ ayrımı (örnek veri)."""
import networkx as nx
import pandas as pd
import pytest

from src import hetero as ht
from src.export import club_gexf, hetero_gexf
from src.graph import hetero_graph
from src.pagerank import pagerank_table
from src.predict import new_pairs
from src.seasons import season_scores
from src.stats import degree_distribution, degree_table


@pytest.fixture(scope="module")
def H(sample):
    t, c, _, _ = sample
    return hetero_graph(t, c, {"Rodri": "İspanya", "Mohamed Salah": "Mısır"})


def test_hetero_counts(sample, H):
    t, c, _, _ = sample
    n = ht.type_counts(H, "main").set_index(["kind", "type"])["count"]
    assert n["node", "player"] == t["player"].nunique() and n["node", "club"] == len(c)
    assert n["node", "league"] == n["edge", "located_in"] == c["league"].nunique()
    assert n["node", "country"] == c["country"].nunique() + 1      # Mısır yeni, İspanya lig ülkesiyle aynı düğüm
    assert n["edge", "from"] == n["edge", "to"] == len(t)
    assert n["edge", "nationality"] == 2 and n["edge", "plays_in"] == len(c)


def test_views(sample, H):
    *_, G, _ = sample
    pr = pagerank_table(G)
    het = ht.hetero_pagerank(H)
    assert het.sum() == pytest.approx(1) and set(het.index) == set(G)
    cmp_ = ht.compare_views(ht.views_table(pr, het, None))
    assert len(cmp_) == 3 and cmp_["spearman"].between(-1, 1).all() and cmp_["top10"].between(0, 10).all()


def test_season_scores(multi_season):
    t, c = multi_season
    scores, stats = season_scores(t, c)
    assert len(scores) == len(c) * 5 and len(stats) == 5
    assert stats["transfers"].sum() == len(t)
    one = scores[scores["season"] == "23/24"]
    assert one["pagerank_count"].sum() == pytest.approx(1)
    idle = one[(one["transfers_in"] == 0) & (one["transfers_out"] == 0)]
    assert (idle["community"] == -1).all()


def test_degree_distribution(sample):
    *_, G, U = sample
    deg = degree_table(G).set_index("club")["degree"]
    assert deg.to_dict() == dict(U.degree())
    d = degree_distribution(deg, "main")
    assert d["clubs"].sum() == len(U) and d["p"].sum() == pytest.approx(1)
    assert d["ccdf"].iloc[0] == pytest.approx(1) and d["ccdf"].is_monotonic_decreasing


def test_gexf_opens(tmp_path, sample, H):
    *_, G, _ = sample
    club_gexf(G, tmp_path / "a.gexf")
    hetero_gexf(H, tmp_path / "b.gexf")
    a, b = nx.read_gexf(tmp_path / "a.gexf"), nx.read_gexf(tmp_path / "b.gexf")
    assert a.number_of_edges() == G.number_of_edges() and a.is_directed()
    assert b.number_of_nodes() == len(H) and b.nodes["club:Arsenal"]["type"] == "club"


def test_new_pairs():
    t = pd.DataFrame({"from_club": ["A", "C"], "to_club": ["B", "A"], "season": ["22/23", "25/26"]})
    X = pd.DataFrame({"a": ["A", "A", "B"], "b": ["B", "C", "C"]})
    assert new_pairs(X, t, "25/26").tolist() == [False, True, True]
    assert new_pairs(X, t).tolist() == [False, False, True]


def test_dashboard_block_is_replaced(tmp_path):
    from src.dashboard import write
    page = tmp_path / "x.html"
    page.write_text('<p>ü</p><script id="data" type="application/json">{"eski":1}</script><p>son</p>', encoding="utf-8")
    write(page, {"ad": "</script>\\1"})
    text = page.read_text(encoding="utf-8")
    assert "eski" not in text and text.count("</script>") == 1 and text.endswith("<p>son</p>")
