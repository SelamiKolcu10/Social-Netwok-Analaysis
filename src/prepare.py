"""SAHİBİ: Muhammet — Transfermarkt CSV'lerini temizler.

Girdi : data/raw/{transfers,players,clubs,competitions}.csv
Çıktı : data/processed/transfers_clean.csv  (player, from_club, to_club, season, fee)
        data/processed/clubs.csv            (club, league, country)
        data/processed/club_values.csv      (club, squad_value)   — M€, Spearman için
        data/processed/players.csv          (player, nationality) — heterojen ağ için
        data/processed/wide_transfers.csv, wide_clubs.csv — geniş ağ (aynı sütunlar)
Ana ağ  : 8 lig, 84 kulüp; iki ucu da bu kulüplerde olan transferler.
Geniş ağ: 5 sezonda 8 ligde oynamış kulüpler (küme düşenler dahil) + onlarla iş yapanlar; en az 5 transferli olanlar.
Adımlar: docs/PROJE_MIMARISI.md bölüm 3 "Temizleme adımları". fee = milyon €.
Sütun adlarını tek başına değiştirme — herkes bu formatı okuyor.

Kullanım:  python -m src.prepare              (data/raw doluysa)
           python -m src.prepare --download   (önce Kaggle'dan indirir, ~250 MB)
"""
import re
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
    "PO1": ("Liga Portugal", "Portekiz"), "NL1": ("Eredivisie", "Hollanda"),
}
SEASONS = ["21/22", "22/23", "23/24", "24/25", "25/26"]
# Beş büyük ligden 12, diğer üç ligden 8 kulüp = 84
CLUBS_PER_LEAGUE = {"GB1": 12, "ES1": 12, "IT1": 12, "L1": 12, "FR1": 12, "TR1": 8, "PO1": 8, "NL1": 8}
WIDE_MIN_TRANSFERS = 5        # geniş ağda bir kulübün en az transfer sayısı (sezon başına ortalama 1)
FIRST_SEASON = 2021           # clubs.last_season >= bu yıl: 5 sezonun en az birinde 8 ligde oynamış
LOAN_RETURN_DAYS = 400        # "yaklaşık bir yıl"
CURRENT_SEASON = 2025         # clubs.last_season: şu an o ligde olan kulüpler

# Transfermarkt kısa adları -> arayüzde görünen ad
RENAME = {
    "Bayern Munich": "Bayern", "Leipzig": "RB Leipzig", "R. Strasbourg": "Strasbourg",
    "Stade Rennais": "Rennes", "Besiktas": "Beşiktaş", "Basaksehir": "Başakşehir",
    "C. Rizespor": "Rizespor", "AC Milan": "Milan", "Sevilla FC": "Sevilla",
    "Celta de Vigo": "Celta Vigo", "1.FC Köln": "Köln", "FC Twente": "Twente",
    "NEC Nijmegen": "NEC", "Vit. Guimarães": "Vitória Guimarães",
}

# Kulüp olmayan kayıtlar ve genç / ikinci takımlar geniş ağa alınmaz
NOT_CLUBS = {"Without Club", "Retired", "Career break", "Unknown", "Ban", "Disqualification"}
YOUTH = re.compile(r"\bU-?\d\d\b|(?<!Willem) II\b| [BC]$|\bYth|Youth|\bJong\b|Primavera|Reserve|\bRes\.|Acad|Castilla|Juvenil")

# Ülke adları: uyruk ve lig ülkesi aynı düğüme düşsün diye tek dilde (Türkçe)
COUNTRY_TR = {
    "Albania": "Arnavutluk", "Algeria": "Cezayir", "Argentina": "Arjantin", "Armenia": "Ermenistan",
    "Australia": "Avustralya", "Austria": "Avusturya", "Azerbaijan": "Azerbaycan", "Belarus": "Belarus",
    "Belgium": "Belçika", "Bosnia-Herzegovina": "Bosna-Hersek", "Brazil": "Brezilya", "Bulgaria": "Bulgaristan",
    "Cameroon": "Kamerun", "Canada": "Kanada", "Cape Verde": "Yeşil Burun Adaları",
    "Central African Republic": "Orta Afrika Cumhuriyeti", "Chad": "Çad", "Chile": "Şili", "China": "Çin",
    "Colombia": "Kolombiya", "Comoros": "Komorlar", "Congo": "Kongo", "Costa Rica": "Kosta Rika",
    "Cote d'Ivoire": "Fildişi Sahili", "Croatia": "Hırvatistan", "Cuba": "Küba", "Curacao": "Curaçao",
    "Cyprus": "Kıbrıs", "Czech Republic": "Çekya", "DR Congo": "Demokratik Kongo", "Denmark": "Danimarka",
    "Dominican Republic": "Dominik Cumhuriyeti", "Ecuador": "Ekvador", "Egypt": "Mısır", "England": "İngiltere",
    "Equatorial Guinea": "Ekvator Ginesi", "Eritrea": "Eritre", "Estonia": "Estonya",
    "Faroe Islands": "Faroe Adaları", "Finland": "Finlandiya", "France": "Fransa",
    "French Guiana": "Fransız Guyanası", "Georgia": "Gürcistan", "Germany": "Almanya", "Ghana": "Gana",
    "Greece": "Yunanistan", "Guinea": "Gine", "Guinea-Bissau": "Gine-Bissau", "Hungary": "Macaristan",
    "Iceland": "İzlanda", "Indonesia": "Endonezya", "Iran": "İran", "Iraq": "Irak", "Ireland": "İrlanda",
    "Israel": "İsrail", "Italy": "İtalya", "Jamaica": "Jamaika", "Japan": "Japonya", "Jordan": "Ürdün",
    "Kazakhstan": "Kazakistan", "Korea, South": "Güney Kore", "Kosovo": "Kosova", "Latvia": "Letonya",
    "Lithuania": "Litvanya", "Luxembourg": "Lüksemburg", "Madagascar": "Madagaskar", "Malaysia": "Malezya",
    "Martinique": "Martinik", "Mauritania": "Moritanya", "Mexico": "Meksika", "Montenegro": "Karadağ",
    "Morocco": "Fas", "Mozambique": "Mozambik", "Netherlands": "Hollanda", "New Caledonia": "Yeni Kaledonya",
    "New Zealand": "Yeni Zelanda", "Niger": "Nijer", "Nigeria": "Nijerya", "North Macedonia": "Kuzey Makedonya",
    "Northern Ireland": "Kuzey İrlanda", "Norway": "Norveç", "Palestine": "Filistin", "Philippines": "Filipinler",
    "Poland": "Polonya", "Portugal": "Portekiz", "Puerto Rico": "Porto Riko", "Romania": "Romanya",
    "Russia": "Rusya", "Rwanda": "Ruanda", "Saudi Arabia": "Suudi Arabistan", "Scotland": "İskoçya",
    "Serbia": "Sırbistan", "Slovakia": "Slovakya", "Slovenia": "Slovenya", "South Africa": "Güney Afrika",
    "Spain": "İspanya", "Suriname": "Surinam", "Sweden": "İsveç", "Switzerland": "İsviçre", "Syria": "Suriye",
    "Tanzania": "Tanzanya", "The Gambia": "Gambiya", "Tunisia": "Tunus", "Ukraine": "Ukrayna",
    "United States": "ABD", "Uzbekistan": "Özbekistan", "Wales": "Galler", "Zambia": "Zambiya",
    "Zimbabwe": "Zimbabve", "Sao Tome and Principe": "São Tomé ve Príncipe",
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


def select_clubs(clubs: pd.DataFrame, players: pd.DataFrame, k: int | dict = CLUBS_PER_LEAGUE) -> pd.DataFrame:
    """Her ligden kadro değeri en yüksek k kulüp (k: tek sayı veya {lig kodu: sayı}).
    clubs.total_market_value boş olduğu için güncel oyuncuların piyasa değeri kulübe göre toplanır."""
    c = clubs[clubs["domestic_competition_id"].isin(LEAGUES)
              & (clubs["last_season"] == CURRENT_SEASON)].copy()
    value = (players[players["last_season"] >= CURRENT_SEASON]
             .groupby("current_club_id")["market_value_in_eur"].sum())
    known = c["total_market_value"].astype(float)
    c["value"] = known.where(known.notna(), c["club_id"].map(value)).fillna(0)
    c = c.sort_values("value", ascending=False)
    order = c.groupby("domestic_competition_id").cumcount()
    limit = c["domestic_competition_id"].map(k) if isinstance(k, dict) else k
    return c[order < limit].reset_index(drop=True)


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


def clean_moves(transfers: pd.DataFrame) -> pd.DataFrame:
    """İki ağın ortak temizliği: tekrarlar, aynı kulüp satırları ve kiralık dönüşleri silinir."""
    t = transfers.drop_duplicates(["player_id", "transfer_date", "from_club_id", "to_club_id"])
    t = t[t["from_club_id"] != t["to_club_id"]]
    return drop_loan_returns(t)


def player_labels(transfers: pd.DataFrame, clubs: pd.DataFrame) -> pd.Series:
    """Oyuncu kimliği -> ad (5 sezonda 8 ligden geçenler). Aynı adı taşıyan farklı oyuncular
    ağda birleşmesin diye adlarına kimlik eklenir."""
    ours = set(clubs.loc[clubs["domestic_competition_id"].isin(LEAGUES), "club_id"])
    t = transfers[transfers["transfer_season"].isin(SEASONS)
                  & (transfers["from_club_id"].isin(ours) | transfers["to_club_id"].isin(ours))]
    p = t.drop_duplicates("player_id").set_index("player_id")["player_name"].astype(str)
    same = p.duplicated(keep=False)
    return p.where(~same, p + " (" + p.index.astype(str) + ")")


def _format(t: pd.DataFrame, name: dict, label: pd.Series) -> pd.DataFrame:
    out = pd.DataFrame({
        "player": t["player_id"].map(label).values,
        "from_club": t["from_club_id"].map(name).values,
        "to_club": t["to_club_id"].map(name).values,
        "season": t["transfer_season"].values,
        "fee": (t["transfer_fee"] / 1e6).round(3).values,   # boş fee boş kalır
    })
    return out.sort_values(["season", "from_club", "to_club", "player"], ignore_index=True)


def clean(transfers, players, clubs, k: int | dict = CLUBS_PER_LEAGUE):
    """Ana ağ. Saf fonksiyon (dosya okumaz/yazmaz) → test edilebilir.
    Döner: transfers_clean, clubs, club_values"""
    top = select_clubs(clubs, players, k)
    ids = set(top["club_id"])
    name = club_names(transfers, ids)
    name.update({i: RENAME.get(n, n) for i, n in zip(top["club_id"], top["name"]) if i not in name})

    t = clean_moves(transfers)
    t = t[t["from_club_id"].isin(ids) & t["to_club_id"].isin(ids) & t["transfer_season"].isin(SEASONS)]
    main = _format(t, name, player_labels(transfers, clubs))

    club_df = pd.DataFrame({
        "club": top["club_id"].map(name),
        "league": top["domestic_competition_id"].map(lambda c: LEAGUES[c][0]),
        "country": top["domestic_competition_id"].map(lambda c: LEAGUES[c][1]),
    })
    values = pd.DataFrame({"club": club_df["club"], "squad_value": (top["value"] / 1e6).round(1)})
    return main, club_df, values


def clean_wide(transfers, players, clubs, competitions, min_transfers: int = WIDE_MIN_TRANSFERS):
    """Geniş ağ: en az bir ucu, 5 sezonun birinde 8 ligde oynamış bir kulüpte olan transferler.
    Genç takımlar ve kulüp olmayan kayıtlar çıkar, çok az transferli kulüpler atılır.
    Döner: wide_transfers, wide_clubs (ligi bilinmeyen kulüpte league/country boş)"""
    core = set(clubs.loc[clubs["domestic_competition_id"].isin(LEAGUES)
                         & (clubs["last_season"] >= FIRST_SEASON), "club_id"])
    t = clean_moves(transfers)
    t = t[t["transfer_season"].isin(SEASONS) & (t["from_club_id"].isin(core) | t["to_club_id"].isin(core))]
    seen = pd.concat([transfers[["from_club_id", "from_club_name"]].set_axis(["id", "name"], axis=1),
                      transfers[["to_club_id", "to_club_name"]].set_axis(["id", "name"], axis=1)]).drop_duplicates()
    bad = set(seen.loc[seen["name"].isin(NOT_CLUBS) | seen["name"].astype(str).str.contains(YOUTH), "id"]) - core
    t = t[~t["from_club_id"].isin(bad) & ~t["to_club_id"].isin(bad)]
    size = pd.concat([t["from_club_id"], t["to_club_id"]]).value_counts()
    keep = set(size[size >= min_transfers].index)
    t = t[t["from_club_id"].isin(keep) & t["to_club_id"].isin(keep)]

    ids = sorted(set(t["from_club_id"]) | set(t["to_club_id"]))
    names = pd.Series(club_names(transfers, set(ids))).reindex(ids)
    same = names.duplicated(keep=False) & ~names.index.isin(core)
    names = names.where(~same, names + " (" + names.index.astype(str) + ")")

    comp = competitions.drop_duplicates("competition_id").set_index("competition_id")
    def place(code):
        if code in LEAGUES:
            return LEAGUES[code]
        if code not in comp.index or pd.isna(comp.at[code, "country_name"]):
            return None, None
        country = COUNTRY_TR.get(comp.at[code, "country_name"], comp.at[code, "country_name"])
        return f"{comp.at[code, 'name'].replace('-', ' ').title()} ({country})", country
    code = clubs.drop_duplicates("club_id").set_index("club_id")["domestic_competition_id"]
    where = [place(code.get(i)) for i in ids]
    club_df = pd.DataFrame({"club": names.values, "league": [w[0] for w in where],
                            "country": [w[1] for w in where]})
    return _format(t, names.to_dict(), player_labels(transfers, clubs)), club_df


def nationality_table(transfers, players, clubs, names) -> pd.DataFrame:
    """Oyuncu -> uyruk (Türkçe ülke adı). names: ağlarda geçen oyuncu adları."""
    label = player_labels(transfers, clubs)
    nat = players.drop_duplicates("player_id").set_index("player_id")["country_of_citizenship"]
    df = pd.DataFrame({"player": label.values, "nationality": label.index.map(nat)})
    df = df[df["player"].isin(set(names))].dropna()
    df["nationality"] = df["nationality"].map(lambda c: COUNTRY_TR.get(c, c))
    return df.sort_values("player", ignore_index=True)


def main() -> None:
    raw, out = DATA / "raw", DATA / "processed"
    if "--download" in sys.argv or not (raw / "transfers.csv").exists():
        download_raw(raw)
    transfers, players, clubs, competitions = (
        pd.read_csv(raw / f, encoding="utf-8", low_memory=False) for f in RAW_FILES)
    main_t, club_df, values = clean(transfers, players, clubs)
    wide_t, wide_c = clean_wide(transfers, players, clubs, competitions)
    people = nationality_table(transfers, players, clubs, set(main_t["player"]) | set(wide_t["player"]))
    out.mkdir(parents=True, exist_ok=True)
    for df, name in ((main_t, "transfers_clean"), (club_df, "clubs"), (values, "club_values"),
                     (people, "players"), (wide_t, "wide_transfers"), (wide_c, "wide_clubs")):
        df.to_csv(out / f"{name}.csv", index=False)
    print(f"Ana ağ: {len(club_df)} kulüp, {len(main_t)} transfer ({main_t['season'].nunique()} sezon), "
          f"bonservisi bilinen {main_t['fee'].notna().sum()}")
    print(f"Geniş ağ: {len(wide_c)} kulüp, {len(wide_t)} transfer, {wide_t['player'].nunique()} oyuncu")


if __name__ == "__main__":
    main()
