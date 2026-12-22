# PageRank FC — Grup 11 (BLM4150)

Futbol transfer ağı. 4 kişi, her biri kendi dosyalarında çalışır.

## Kurallar
- Arayüz hesap yapmaz; sadece `outputs/*.csv` okur. Hesap `src/` + `run_all.py` içinde.
- Ortak format değişmez: `transfers_clean.csv` (player, from_club, to_club, season, fee), `clubs.csv` (club, league, country).
- Dosya sahipliği her dosyanın ilk satırında yazar (`SAHİBİ:`). Başkasının dosyasına dokunmadan önce sor.
- Ortak dosyalar (`src/paths.py`, `src/graph.py`, `app/core/*`) değişikliği gruba duyurulur.
- Dal adı: `isim/konu` (örn. `yunus/divrank`). Ana dala eklemeden önce `python run_all.py` örnek veride geçmeli.

## Komutlar
- Kurulum: `python -m venv .venv && .venv\Scripts\pip install -r requirements.txt`
- Pipeline: `.venv\Scripts\python run_all.py [adım ...]`
- Test: `.venv\Scripts\python -m pytest -q --tb=short`
- Gerçek veri (yeniden): `.venv\Scripts\python -m src.prepare --download`
- Arayüz: `.venv\Scripts\streamlit run app/Ana_Sayfa.py`

## Belgeler (bütünü okunmaz; sadece ilgili bölüm, satır no ile)
`docs/PROJE_MIMARISI.md`: 1 Kim ne yapıyor (8) · 3 Veri (77) · 4 Ağ (108) ·
5.1 Selami (165) · 5.2 Muhammet (197) · 5.3 Yunus (222) · 5.4 Batuhan (275) ·
6 Arayüz (358) · 7 Yol haritası (423) · 9 Örnek veri (474)
- İlerleme: `docs/plans/ilerleme.md` · Sonuçlar/rapor taslağı: `docs/RAPOR.md`
- Klasör notları: `src/CLAUDE.md`, `app/CLAUDE.md` (sadece o klasörde yüklenir)

## Okunmayacaklar
`.venv/`, `data/raw/`, `data/processed/`, `outputs/` (CSV'leri `head` ile incele), `*.parquet`.
