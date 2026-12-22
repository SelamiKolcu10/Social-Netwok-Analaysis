"""SAHİBİ: Muhammet — Transfermarkt CSV'lerini temizler.

Girdi : data/raw/{transfers,players,clubs,competitions}.csv
Çıktı : data/processed/transfers_clean.csv  (player, from_club, to_club, season, fee)
        data/processed/clubs.csv            (club, league, country)
Adımlar: docs/PROJE_MIMARISI.md bölüm 3 "Temizleme adımları".
Sütun adlarını tek başına değiştirme — herkes bu formatı okuyor.
"""
import pandas as pd

from src.paths import DATA

LEAGUES = ["Premier League", "La Liga", "Serie A", "Bundesliga", "Ligue 1", "Süper Lig"]
SEASONS = ["21/22", "22/23", "23/24", "24/25", "25/26"]
CLUBS_PER_LEAGUE = 8


def main() -> None:
    raw = DATA / "raw"
    # TODO(Muhammet): 1) 5 sezonu tut  2) 48 kulübü seç  3) iki ucu 48'de olanları tut
    # 4) tekrar/aynı kulüp satırlarını sil  5) kiralık dönüşlerini çıkar  6) boş fee kalsın
    raise NotImplementedError(f"{raw} içindeki CSV'leri temizle")


if __name__ == "__main__":
    main()
