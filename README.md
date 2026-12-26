# PageRank FC — Futbol Transfer Ağı

BLM4150 Sosyal Ağ Analizine Giriş · Grup 11 · Selami Kolcu · Muhammet Akdaş · Yunus İnak · Batuhan Aktaş

## Çalıştırma
```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python run_all.py              # outputs/ klasörünü doldurur
.venv\Scripts\python -m pytest -q            # testler (örnek veri + arayüz)
.venv\Scripts\streamlit run app/Ana_Sayfa.py
```
Temizlenmiş gerçek veri (`data/processed/`, 8 lig · 84 kulüp · 1.859 transfer · 21/22–25/26) depoda hazır.
Baştan üretmek için: `.venv\Scripts\python -m src.prepare --download` (Kaggle `davidcariboo/player-scores`, ~250 MB).
`data/processed/` yoksa otomatik olarak `data/sample/` kullanılır.

Sonuçlar ve rapor taslağı: `docs/RAPOR.md` · Kurulumsuz etkileşimli sayfa: `docs/PageRankFC.html` · Kişi kişi görev rehberi: `docs/Gorev.html`.

## Kim nerede çalışır?
| Kişi | src/ | Arayüz sayfası | Çıktılar |
|---|---|---|---|
| Selami | `community.py`, `seasons.py`, `findings.py`, `dashboard.py` | `Ana_Sayfa.py`, `pages/2_Gruplar_ve_Kopruler.py`, `app/core/` | communities, betweenness, community_*, season_scores, season_stats, findings |
| Muhammet | `prepare.py`, `graph.py`, `pagerank.py`, `hetero.py` | `pages/1_Guc_Siralamasi.py`, `pages/5_Agin_Tamami.py` | pagerank, pagerank_value, hetero_stats, nationality, views, views_compare, wide_* |
| Yunus | `divrank.py`, `stats.py`, `embedding.py`, `export.py` | `pages/3_Cesitlilik.py` | divrank, diversity, stats, degrees, degree_distribution, gephi/, embeddings, embeddings_2d |
| Batuhan | `simrank.py`, `predict.py` | `pages/4_Benzerlik_ve_Tahmin.py` | simrank, player_simrank, simrank_compare, predictions, model_scores, feature_importance |

Her sayfa aynı şablonu kullanır: sahip etiketi → tek cümlelik sonuç → ağ → tablo → "Bu sayfa nasıl okunur?".
Ortak bileşenler `app/core/ui.py` içinde, renkler sadece `app/core/theme.py` içinde. Sayfadaki sonuç cümleleri `src/findings.py` ile pipeline'da üretilir.

Ayrıntılar: `docs/PROJE_MIMARISI.md`, diyagram: `docs/PageRankFC_Mimari.png`.
