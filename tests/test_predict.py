"""Tahmin hattı: sızıntı yok, çıktılar doğru biçimde."""
import pandas as pd

from src.predict import pair_table, run, season_split


def test_season_split():
    s = season_split(["25/26", "21/22", "23/24", "22/23", "24/25"])
    assert s["train"] == (["21/22", "22/23", "23/24"], "24/25")
    assert s["test"] == (["22/23", "23/24", "24/25"], "25/26")
    assert s["future"] == (["23/24", "24/25", "25/26"], None)


def test_no_leakage(multi_season):
    """Cevap sezonundaki transferler değişse de özellikler değişmemeli."""
    t, c = multi_season
    feats = ["21/22", "22/23", "23/24"]
    X1 = pair_table(t, c, feats, "24/25", use_n2v=False)
    t2 = t[t["season"] != "24/25"]
    X2 = pair_table(t2, c, feats, None, use_n2v=False)
    cols = [k for k in X1 if k not in ("label",)]
    pd.testing.assert_frame_equal(X1[cols], X2[cols])
    n = len(c)
    assert len(X1) == n * (n - 1) // 2
    assert set(X1["label"]) <= {0, 1}


def test_run_end_to_end(multi_season):
    t, c = multi_season
    scores, future, imp, meta = run(t, c, use_n2v=False)
    s = dict(zip(scores["metric"], scores["value"]))
    for k in ("rf_auc", "rf_ap", "baseline_auc", "baseline_ap"):
        assert 0 <= s[k] <= 1
    assert future["probability"].between(0, 1).all()
    assert future["probability"].is_monotonic_decreasing
    n = len(c)
    assert future["rank"].tolist() == list(range(1, n * (n - 1) // 2 + 1))      # her çift sorgulanabilir
    assert {"n2v_cos", "simrank", "past", "common"} <= set(future.columns)
    assert meta["future"] == ["23/24", "24/25", "25/26"]
    assert abs(imp["importance"].sum() - 1) < 1e-9
