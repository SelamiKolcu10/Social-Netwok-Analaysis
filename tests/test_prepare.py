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
    assert len(c) == 2 * len(prepare.LEAGUES) and set(c.columns) == {"club", "league", "country"}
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


def test_clubs_per_league_can_differ():
    _, players, clubs = _raw()
    k = {code: (2 if code == "GB1" else 1) for code in prepare.LEAGUES}
    top = prepare.select_clubs(clubs, players, k)["domestic_competition_id"].value_counts()
    assert top["GB1"] == 2 and top.sum() == len(prepare.LEAGUES) + 1
    assert set(prepare.CLUBS_PER_LEAGUE) == set(prepare.LEAGUES)


def test_same_name_players_stay_apart():
    t, _, clubs = _raw()
    t.loc[t["player_id"].isin([1, 3]), "player_name"] = "Vitinha"
    label = prepare.player_labels(t, clubs)
    assert label[1] == "Vitinha (1)" and label[3] == "Vitinha (3)" and label[2] == "P2"


def test_clean_wide():
    t, players, clubs = _raw()
    extra = t.iloc[[0]].assign(player_id=50, player_name="P50")
    t = pd.concat([t,
                   extra.assign(to_club_id=5000, to_club_name="Dış Kulüp"),
                   extra.assign(player_id=51, player_name="P51", to_club_id=6000, to_club_name="K103 U21"),
                   extra.assign(player_id=52, player_name="P52", to_club_id=515, to_club_name="Without Club"),
                   ], ignore_index=True)
    comps = pd.DataFrame({"competition_id": ["GB1"], "name": ["premier-league"], "country_name": ["England"]})
    wt, wc = prepare.clean_wide(t, players, clubs, comps, min_transfers=1)
    names = set(wc["club"])
    assert "Dış Kulüp" in names and "K103 U21" not in names and "Without Club" not in names
    assert "K101" in names                          # ana ağa seçilmeyen lig kulübü geniş ağda var
    assert wc.loc[wc["club"] == "Dış Kulüp", "league"].isna().all()
    assert not ((wt["player"] == "P2") & (wt["to_club"] == "K103")).any()      # kiralık dönüşü yok
    assert "Willem II" not in {n for n in ["Willem II"] if prepare.YOUTH.search(n)}


def test_clean_wide_keeps_relegated_clubs():
    """2022'de küme düşen kulüp geniş ağın çekirdeğinde; 5 sezondan önce düşen değil."""
    t, players, clubs = _raw()
    row = t.iloc[[0]]
    t = pd.concat([row.assign(player_id=60 + i, player_name=f"P{60 + i}", from_club_id=a, from_club_name=an,
                              to_club_id=b, to_club_name=bn)
                   for i, (a, an, b, bn) in enumerate([(7000, "Düşen", 8000, "Alıcı"), (7001, "Eski", 8001, "Uzak")])])
    old = clubs.iloc[[0]]
    clubs = pd.concat([clubs, old.assign(club_id=7000, name="Düşen", last_season=2022),
                       old.assign(club_id=7001, name="Eski", last_season=2015)], ignore_index=True)
    comps = pd.DataFrame({"competition_id": ["GB1"], "name": ["premier-league"], "country_name": ["England"]})
    _, wc = prepare.clean_wide(t, players, clubs, comps, min_transfers=1)
    assert set(wc["club"]) == {"Düşen", "Alıcı"}


def test_nationality_shares_country_names_with_leagues():
    t, players, clubs = _raw()
    people = pd.DataFrame({"player_id": [1, 2], "country_of_citizenship": ["England", "Peru"]})
    n = dict(prepare.nationality_table(t, people, clubs, ["P1", "P2"]).itertuples(index=False))
    assert n == {"P1": "İngiltere", "P2": "Peru"}
