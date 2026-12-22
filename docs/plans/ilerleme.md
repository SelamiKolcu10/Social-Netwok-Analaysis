# İlerleme

## Aşama 1 — Hazırlık
- [x] Klasör yapısı, örnek veri (`data/sample/`)
- [x] `src/` modülleri (mimari belgeden), `run_all.py`
- [x] Örnek veride tüm sonuçlar belgeyle tutuyor (testlerde: `tests/test_sample_results.py`)
- [x] Arayüz iskeleti: `app/core/` (theme, data, ui) + 5 sayfa
- [x] CLAUDE.md (kök + src + app), README, requirements, .gitignore
- [x] `.claude/settings.json` deny kuralları: içerik hazır (aşağıda); Katman kancası ajan yazmasını engellediği için yapıştırılması yeterli

## Aşama 2–4 — Algoritmalar, yapay zekâ, birleştirme (tamam, dal `selami/tamamlama`)
- [x] Muhammet: `prepare.py` (Kaggle indir + temizle, kiralık dönüşü), 48 kulüp yeterli; Spearman kadro değeri
- [x] Selami: 20 seed modülerlik aralığı, grup×lig + NMI/ARI, `src/findings.py` sonuç cümleleri
- [x] Yunus: çeşitlilik ölçüleri (lig / grup / bağlı çift, yönsüz PR ile), Node2Vec 2B harita
- [x] Batuhan: sezon ayrımlı sızıntısız tahmin, özellik önemi, oyuncu–kulüp SimRank karşılaştırması
- [x] Tüm sayfalar gerçek sonuçları ve sonuç cümlesini gösteriyor
- [x] `tests/` 20 test geçiyor (örnek veri sayıları, temizleme, sızıntı, AppTest)

## Aşama 5 — Teslim (insan işi)
- [x] Rapor taslağı gerçek sayılarla: `docs/RAPOR.md` (herkes kendi bölümünü son hâline getirir)
- [x] Hoca kapsam mesajı hazır: `docs/SUNUM.md` (gönderilmesi yeterli)
- [x] Prova metni ve olası sorular hazır: `docs/SUNUM.md`
- [x] Dal `main`'e birleştirildi, GitHub'a gönderildi

## `.claude/settings.json` (kopyala-yapıştır)
```json
{ "permissions": { "deny": [
  "Read(./.venv/**)", "Read(./data/raw/**)", "Read(./outputs/**)", "Read(./**/__pycache__/**)"
] } }
```
