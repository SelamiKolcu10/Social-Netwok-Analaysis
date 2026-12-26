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


@pytest.mark.parametrize("page", PAGES)
def test_page_runs_with_one_season(page):
    """Sezon seçilince de her sayfa hatasız açılmalı."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / page), default_timeout=120).run()
    box = next(b for b in at.sidebar.selectbox if b.label == "Sezon")
    if len(box.options) < 2:
        pytest.skip("örnek veri tek sezonluk")
    box.set_value(box.options[1]).run()
    assert not at.exception, [e.value for e in at.exception]


def test_pair_question_and_node2vec():
    """Seçilen iki kulübün puanı predictions.csv ile aynı; Node2Vec listesi de açılıyor."""
    import pandas as pd
    from streamlit.testing.v1 import AppTest
    path = ROOT / "outputs/predictions.csv"
    if not path.exists() or "n2v_cos" not in pd.read_csv(path, nrows=1):
        pytest.skip("gerçek veri tahmini yok")
    r = pd.read_csv(path).iloc[-1]
    at = AppTest.from_file(str(ROOT / "app/pages/4_Benzerlik_ve_Tahmin.py"), default_timeout=120).run()
    pick = lambda label, v: next(b for b in at.selectbox if b.label == label).set_value(v).run()
    pick("Birinci kulüp", r["b"]), pick("İkinci kulüp", r["a"])
    shown = {m.label: m.value for m in at.metric}
    assert shown["Model puanı"] == f"{r['probability']:.2f}"
    assert shown["Sırası"] == f"{r['rank']} / {r['rank']}"
    next(x for x in at.radio if x.label == "Neye göre?").set_value("Node2Vec").run()
    assert not at.exception
    assert any("Node2Vec benzerliği" in d.value.columns for d in at.dataframe)
