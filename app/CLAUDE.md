# app/ — Streamlit arayüzü
- Sayfa şablonu (her sayfada aynı): `import boot` → `ui.page_header(başlık, sahip, sonuç_cümlesi)` → ana görsel (`ui.network`) → tablo → `ui.explain(...)`.
- Renk/font sadece `core/theme.py` içinde. Sayfaya sabit renk yazma.
- Sonuç cümlesi: `ui.finding("sayfa")` (src/findings.py üretir, elle yazma).
- Veri okuma: `ui.need("x.csv")` (yoksa boş durum gösterir) veya `ui.read_output`. Sayfada hesap yapma.
- Lig ve sezon süzgeci ortak: `ui.filters()` / `ui.season_filter()`; sezon sonuçları `season_scores.csv` dosyasından gelir.
- `core/data.py` Streamlit'e bağımlı değil (mobil/API'ye taşınabilir); Streamlit önbelleği `core/ui.py` içinde.
- pyvis tıklaması Streamlit'e bilgi göndermez → kulüp seçimi `st.selectbox`.
- Sayfa sahipleri: Ana_Sayfa + 2_Gruplar = Selami · 1_Guc + 5_Agin_Tamami = Muhammet · 3_Cesitlilik = Yunus · 4_Benzerlik = Batuhan.
