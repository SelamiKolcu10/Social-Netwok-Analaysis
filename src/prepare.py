"""SAHİBİ: Muhammet — Transfermarkt CSV'lerini temizler.

Girdi : data/raw/{transfers,players,clubs,competitions}.csv
Çıktı : data/processed/transfers_clean.csv  (player, from_club, to_club, season, fee)
        data/processed/clubs.csv            (club, league, country)
        data/processed/club_values.csv      (club, squad_value)   — M€, Spearman için
Adımlar: docs/PROJE_MIMARISI.md bölüm 3 "Temizleme adımları". fee = milyon €.
Sütun adlarını tek başına değiştirme — herkes bu formatı okuyor.

Kullanım:  python -m src.prepare              (data/raw doluysa)
           python -m src.prepare --download   (önce Kaggle'dan indirir, ~250 MB)
"""
import sys
import zipfile
from pathlib import Path

import pandas as pd

from src.paths import DATA

KAGGLE_URL = "https://www.kaggle.com/api/v1/datasets/download/davidcariboo/player-scores"
RAW_FILES = ["transfers.csv", "players.csv", "clubs.csv", "competitions.csv"]

# Transfermarkt yarışma kodu -> (lig, ülke)
LEAGUES = {
    "GB1": ("Premier League", "İngiltere"), "ES1": ("La Liga", "İspanya"),
    "IT1": ("Serie A", "İtalya"), "L1": ("Bundesliga", "Almanya"),
    "FR1": ("Ligue 1", "Fransa"), "TR1": ("Süper Lig", "Türkiye"),
}
SEASONS = ["21/22", "22/23", "23/24", "24/25", "25/26"]
CLUBS_PER_LEAGUE = 8          # ağ seyrek çıkmadı (bkz. docs/plans/tamamlama.md)
LOAN_RETURN_DAYS = 400        # "yaklaşık bir yıl"
CURRENT_SEASON = 2025         # clubs.last_season: şu an o ligde olan kulüpler

# Transfermarkt kısa adları -> arayüzde görünen ad
RENAME = {
    "Bayern Munich": "Bayern", "Leipzig": "RB Leipzig", "R. Strasbourg": "Strasbourg",
    "Stade Rennais": "Rennes", "Besiktas": "Beşiktaş", "Basaksehir": "Başakşehir",
    "C. Rizespor": "Rizespor", "AC Milan": "Milan",
}


def download_raw(raw: Path) -> None:
    import urllib.request
    raw.mkdir(parents=True, exist_ok=True)
    zpath = raw / "dataset.zip"
    print(f"İndiriliyor: {KAGGLE_URL}")
    urllib.request.urlretrieve(KAGGLE_URL, zpath)
    with zipfile.ZipFile(zpath) as z:
        for f in RAW_FILES:
            z.extract(f, raw)
    zpath.unlink()


def select_clubs(clubs: pd.DataFrame, players: pd.DataFrame, k: int = CLUBS_PER_LEAGUE) -> pd.DataFrame:
    """Her ligden kadro değeri en yüksek k kulüp. clubs.total_market_value boş olduğu için
    güncel oyuncuların piyasa değeri kulübe göre toplanır."""
    c = clubs[clubs["domestic_competition_id"].isin(LEAGUES)
              & (clubs["last_season"] == CURRENT_SEASON)].copy()
    value = (players[players["last_season"] >= CURRENT_SEASON]
             .groupby("current_club_id")["market_value_in_eur"].sum())
    known = c["total_market_value"].astype(float)
    c["value"] = known.where(known.notna(), c["club_id"].map(value)).fillna(0)
    return (c.sort_values("value", ascending=False)
             .groupby("domestic_competition_id").head(k)
             .reset_index(drop=True))


def drop_loan_returns(t: pd.DataFrame, days: int = LOAN_RETURN_DAYS) -> pd.DataFrame:
    """A→B'den sonra `days` gün içinde bedelsiz B→A dönüşü varsa dönüş satırını siler.
    Tüm tablo üzerinde çalışır ki pencereden önce başlayan kiralıklar da yakalansın."""
    t = t.assign(_d=pd.to_datetime(t["transfer_date"], errors="coerce"))
    t = t.sort_values(["player_id", "_d"], kind="stable")
    prev = t.groupby("player_id")[["from_club_id", "to_club_id", "_d"]].shift()
    is_return = ((t["from_club_id"] == prev["to_club_id"])
                 & (t["to_club_id"] == prev["from_club_id"])
                 & ((t["_d"] - prev["_d"]).dt.days <= days)
                 & (t["transfer_fee"].fillna(0) == 0))
    return t.loc[~is_return].drop(columns="_d")


def club_names(t: pd.DataFrame, ids) -> dict:
    """Kulüp kimliği -> transfer tablosunda en sık geçen kısa ad."""
    names = pd.concat([
        t[["from_club_id", "from_club_name"]].set_axis(["id", "name"], axis=1),
        t[["to_club_id", "to_club_name"]].set_axis(["id", "name"], axis=1),
    ])
    names = names[names["id"].isin(ids)].groupby("id")["name"].agg(lambda s: s.value_counts().index[0])
    return {i: RENAME.get(n, n) for i, n in names.items()}


def clean(transfers, players, clubs, k: int = CLUBS_PER_LEAGUE):
    """Saf fonksiyon (dosya okumaz/yazmaz) → test edilebilir.
    Döner: transfers_clean, clubs, club_values"""
    top = select_clubs(clubs, players, k)
    ids = set(top["club_id"])
    name = club_names(transfers, ids)
    name.update({i: RENAME.get(n, n) for i, n in zip(top["club_id"], top["name"]) if i not in name})

    t = transfers.drop_duplicates(["player_id", "transfer_date", "from_club_id", "to_club_id"])
    t = t[t["from_club_id"] != t["to_club_id"]]
    t = drop_loan_returns(t)
    t = t[t["from_club_id"].isin(ids) & t["to_club_id"].isin(ids)]

    def fmt(x):
        return pd.DataFrame({
            "player": x["player_name"].values,
            "from_club": x["from_club_id"].map(name).values,
            "to_club": x["to_club_id"].map(name).values,
            "season": x["transfer_season"].values,
            "fee": (x["transfer_fee"] / 1e6).round(3).values,   # boş fee boş kalır
        })

    main = fmt(t[t["transfer_season"].isin(SEASONS)])
    main = main.sort_values(["season", "from_club", "to_club", "player"], ignore_index=True)

    club_df = pd.DataFrame({
        "club": top["club_id"].map(name),
        "league": top["domestic_competition_id"].map(lambda c: LEAGUES[c][0]),
        "country": top["domestic_competition_id"].map(lambda c: LEAGUES[c][1]),
    })
    values = pd.DataFrame({"club": club_df["club"], "squad_value": (top["value"] / 1e6).round(1)})
    return main, club_df, values


def main() -> None:
    raw, out = DATA / "raw", DATA / "processed"
    if "--download" in sys.argv or not (raw / "transfers.csv").exists():
        download_raw(raw)
    read = lambda f: pd.read_csv(raw / f, encoding="utf-8")
    main_t, club_df, values = clean(read("transfers.csv"), read("players.csv"), read("clubs.csv"))
    out.mkdir(parents=True, exist_ok=True)
    main_t.to_csv(out / "transfers_clean.csv", index=False)
    club_df.to_csv(out / "clubs.csv", index=False)
    values.to_csv(out / "club_values.csv", index=False)
    print(f"{len(club_df)} kulüp, {len(main_t)} transfer ({main_t['season'].nunique()} sezon), "
          f"bonservisi bilinen {main_t['fee'].notna().sum()}")


if __name__ == "__main__":
    main()
