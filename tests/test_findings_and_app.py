"""Sonuç cümleleri ve Streamlit sayfaları (AppTest) — örnek veriyle, geçici outputs klasöründe."""
from pathlib import Path

import pytest

from src.findings import build, num

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["app/Ana_Sayfa.py"] + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "app/pages").glob("*.py"))


def test_num():
    assert num(0.2305) == "0,23" and num(-0.144) == "−0,14" and num(14.1, 0) == "14"


def test_findings_missing_outputs(tmp_path, sample):
    t, c, _, _ = sample
    assert build(tmp_path, t, c).empty


def test_findings_on_sample(tmp_path, sample):
    t, c, G, U = sample
    from src.community import betweenness, league_overlap, louvain, seed_range
    from src.pagerank import pagerank_table
    from src.stats import basic_stats
    import pandas as pd
    pagerank_table(G).to_csv(tmp_path / "pagerank.csv", index=False)
    betweenness(U).to_csv(tmp_path / "betweenness.csv", index=False)
    basic_stats(G, U).to_csv(tmp_path / "stats.csv", index=False)
    groups, q = louvain(U)
    groups.to_csv(tmp_path / "communities.csv", index=False)
    seed_range(U, range(3)).to_csv(tmp_path / "community_seeds.csv", index=False)
    _, s = league_overlap(groups, c)
    pd.DataFrame([{"metric": "modularity", "value": q}] + [{"metric": k, "value": v} for k, v in s.items()]
                 ).to_csv(tmp_path / "community_scores.csv", index=False)
    f = build(tmp_path, t, c).set_index("page")["text"]
    assert {"home", "power", "groups"} <= set(f.index)
    assert "Beşiktaş" in f["power"] and "Man City" in f["home"]


@pytest.mark.parametrize("page", PAGES)
def test_page_runs(page):
    """Sayfa outputs/ ne durumdaysa (dolu ya da boş) hata vermeden açılmalı."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / page), default_timeout=120).run()
    assert not at.exception, [e.value for e in at.exception]
