"""prepare.clean: yapay Transfermarkt tablolarıyla temizleme kuralları."""
import numpy as np
import pandas as pd

from src import prepare


def _raw():
    # Her ligde 3 kulüp; değer = id (büyük id = değerli). k=2 ile her ligden en değerli 2 seçilir.
    codes = list(prepare.LEAGUES)
    clubs = pd.DataFrame([{"club_id": 100 * i + j, "name": f"K{i}{j}", "domestic_competition_id": code,
                           "total_market_value": np.nan, "last_season": prepare.CURRENT_SEASON}
                          for i, code in enumerate(codes, 1) for j in (1, 2, 3)])
    clubs.loc[len(clubs)] = {"club_id": 999, "name": "Eski", "domestic_competition_id": "GB1",
                             "total_market_value": np.nan, "last_season": 2015}   # artık ligde değil
    players = pd.DataFrame({"current_club_id": clubs["club_id"], "last_season": prepare.CURRENT_SEASON,
                            "market_value_in_eur": clubs["club_id"] * 1e6})
    players.loc[clubs["club_id"] == 999, "market_value_in_eur"] = 1e12
    A, B, C, X = 103, 203, 303, 101       # A,B,C seçilir; X (her ligin en ucuzu) seçilmez

    def tr(pid, date, season, f, t, fee):
        return {"player_id": pid, "player_name": f"P{pid}", "transfer_date": date, "transfer_season": season,
                "from_club_id": f, "to_club_id": t, "from_club_name": f"K{f}", "to_club_name": f"K{t}",
                "transfer_fee": fee}
    transfers = pd.DataFrame([
        tr(1, "2022-07-01", "22/23", A, B, 50e6),        # normal transfer
        tr(1, "2022-07-01", "22/23", A, B, 50e6),        # tekrar → silinir
        tr(2, "2022-08-01", "22/23", A, C, 0),           # kiralık
        tr(2, "2023-06-30", "22/23", C, A, 0),           # kiralık dönüşü → silinir
        tr(3, "2022-08-01", "22/23", B, C, np.nan),      # boş fee kalır
        tr(4, "2022-08-01", "22/23", A, X, 1e6),         # X seçilmedi → çıkar
        tr(5, "2019-08-01", "19/20", A, B, 1e6),         # pencere dışı → çıkar
        tr(6, "2026-07-01", "26/27", A, B, 1e6),         # 2026 yazı → çıkar
        tr(7, "2022-08-01", "22/23", A, A, 0),           # aynı kulüp → çıkar
        tr(8, "2022-08-01", "22/23", B, A, 0),           # bedelsiz
        tr(8, "2024-08-01", "24/25", A, B, 0),           # 2 yıl sonra geri dönüş → kiralık değil, kalır
    ])
    return transfers, players, clubs


def test_clean_rules():
    t, c, values = prepare.clean(*_raw(), k=2)
    assert len(c) == 12 and set(c.columns) == {"club", "league", "country"}
    assert "Eski" not in set(c["club"])
    assert list(t.columns) == ["player", "from_club", "to_club", "season", "fee"]
    assert sorted(t["player"]) == ["P1", "P2", "P3", "P8", "P8"]
    assert t.loc[t["player"] == "P1", "fee"].iloc[0] == 50.0           # milyon €
    assert t.loc[t["player"] == "P3", "fee"].isna().all()
    assert set(t["season"]) <= set(prepare.SEASONS)
    assert set(values.columns) == {"club", "squad_value"}


def test_drop_loan_returns_only_within_window():
    t, _, _ = _raw()
    out = prepare.drop_loan_returns(t, days=400)
    assert len(t) - len(out) == 1
    assert not ((out["player_id"] == 2) & (out["from_club_id"] == 303)).any()
