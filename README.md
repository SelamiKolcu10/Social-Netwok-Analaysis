# PageRank FC — Futbol Transfer Ağı

BLM4150 Sosyal Ağ Analizine Giriş · Grup 11 · Selami Kolcu · Muhammet Akdaş · Yunus İnak · Batuhan Aktaş

## Çalıştırma
```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python run_all.py              # outputs/ klasörünü doldurur
.venv\Scripts\streamlit run app/Ana_Sayfa.py
```
Gerçek veri `data/processed/` içinde yoksa otomatik olarak `data/sample/` kullanılır.

## Kim nerede çalışır?
| Kişi | src/ | Arayüz sayfası | Çıktılar |
|---|---|---|---|
| Selami | `community.py` | `Ana_Sayfa.py`, `pages/2_Gruplar_ve_Kopruler.py`, `app/core/` | communities, betweenness |
| Muhammet | `prepare.py`, `graph.py`, `pagerank.py` | `pages/1_Guc_Siralamasi.py` | pagerank |
| Yunus | `divrank.py`, `stats.py`, `embedding.py` | `pages/3_Cesitlilik.py` | divrank, stats, degrees, embeddings |
| Batuhan | `simrank.py`, `predict.py` | `pages/4_Benzerlik_ve_Tahmin.py` | simrank, predictions, model_scores |

Her sayfa aynı şablonu kullanır: sahip etiketi → tek cümlelik sonuç → ağ → tablo → "Bu sayfa nasıl okunur?".
Ortak bileşenler `app/core/ui.py` içinde, renkler sadece `app/core/theme.py` içinde. Kendi işin `TODO(isim)` ile işaretli.

Ayrıntılar: `docs/PROJE_MIMARISI.md`, diyagram: `docs/PageRankFC_Mimari.png`.
