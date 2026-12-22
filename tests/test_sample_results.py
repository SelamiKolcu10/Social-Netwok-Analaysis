"""Örnek veride belgedeki (PROJE_MIMARISI bölüm 5) sayılar tutuyor mu?"""
import pytest

from src.community import betweenness, league_overlap, louvain, seed_range
from src.divrank import divrank, diversity, undirected_pagerank
from src.pagerank import pagerank_table, top_overlap
from src.simrank import compare, most_similar, player_club_simrank, simrank_table
from src.stats import basic_stats, degree_table


def test_graph_shape(sample):
    t, c, G, U = sample
    assert G.number_of_nodes() == len(c)
    assert sum(d["count"] for *_, d in G.edges(data=True)) == len(t)
    # yönsüz ağ A→B ve B→A ağırlıklarını toplar
    assert sum(d["count"] for *_, d in U.edges(data=True)) == len(t)


def test_pagerank(sample):
    *_, G, _ = sample
    pr = pagerank_table(G)
    assert pr.iloc[0]["club"] == "Beşiktaş"
    assert pr.iloc[0]["pagerank_count"] == pytest.approx(0.128, abs=1e-3)
    rev = pr.nlargest(1, "reverse_pagerank").iloc[0]
    assert rev["club"] == "PSG" and rev["reverse_pagerank"] == pytest.approx(0.088, abs=1e-3)
    assert 0 <= top_overlap(pr) <= 10


def test_louvain_and_betweenness(sample):
    t, c, G, U = sample
    groups, q = louvain(U)
    assert q == pytest.approx(0.61, abs=0.01)
    assert set(groups["club"]) == set(U)
    bt = betweenness(U).set_index("club")["betweenness"]
    assert bt.idxmax() == "Man City"
    assert bt["Man City"] == pytest.approx(0.377, abs=1e-3)
    assert bt["Newcastle"] == pytest.approx(0.263, abs=1e-3)


def test_seed_range_and_league_overlap(sample):
    t, c, G, U = sample
    seeds = seed_range(U, range(20))
    assert len(seeds) == 20 and set(seeds["groups"]) <= {4, 5, 6, 7}
    groups, _ = louvain(U)
    table, scores = league_overlap(groups, c)
    assert table.to_numpy().sum() == len(c)
    assert 0 <= scores["nmi"] <= 1


def test_stats(sample):
    *_, G, U = sample
    s = dict(basic_stats(G, U).itertuples(index=False))
    assert s["giant_size"] == 18 and s["diameter"] == 7
    assert len(degree_table(G)) == G.number_of_nodes()


def test_divrank(sample):
    t, c, G, U = sample
    dr = divrank(U)
    assert list(dr["club"][:4]) == ["Man City", "Beşiktaş", "Liverpool", "Milan"]
    assert dr["divrank"].sum() == pytest.approx(1.0)
    groups, _ = louvain(U)
    div = diversity({"PR": pagerank_table(G)["club"], "PR_u": undirected_pagerank(U)["club"],
                     "DivRank": dr["club"]}, U, c, groups, k=8).set_index("ranking")
    # belge: ilk 8'de bağlı çift PageRank'te 4, DivRank'te 1
    assert div.loc["PR", "connected_pairs"] == 4
    assert div.loc["DivRank", "connected_pairs"] == 1


def test_simrank(sample):
    t, c, G, U = sample
    sim = simrank_table(G)
    assert sim.loc["Arsenal", "Tottenham"] == pytest.approx(0.40, abs=0.01)
    assert sim.loc["Galatasaray", "Trabzonspor"] == pytest.approx(0.32, abs=0.01)
    assert len(most_similar(sim, "Arsenal")) == 3
    ps = player_club_simrank(t)
    assert ps.loc["Arsenal", "Tottenham"] == pytest.approx(0.12, abs=0.01)
    assert ps.loc["Galatasaray", "Trabzonspor"] == pytest.approx(0.06, abs=0.01)
    df, rho = compare(sim, ps)
    assert len(df) == len(ps) * (len(ps) - 1) // 2 and -1 <= rho <= 1
