# İlerleme

## Aşama 1 — Hazırlık
- [x] Klasör yapısı, örnek veri (`data/sample/`)
- [x] `src/` modülleri (mimari belgeden), `run_all.py`
- [x] Örnek veride tüm sonuçlar belgeyle tutuyor (testlerde: `tests/test_sample_results.py`)
- [x] Arayüz iskeleti: `app/core/` (theme, data, ui) + 5 sayfa
- [x] CLAUDE.md (kök + src + app), README, requirements, .gitignore
- [ ] `.claude/settings.json` deny kuralları (Selami elle ekleyecek; Katman kancası ajan yazmasını engelliyor)

## Aşama 2–4 — Algoritmalar, yapay zekâ, birleştirme (tamam, dal `selami/tamamlama`)
- [x] Muhammet: `prepare.py` (Kaggle indir + temizle, kiralık dönüşü), 48 kulüp yeterli; Spearman kadro değeri
- [x] Selami: 20 seed modülerlik aralığı, grup×lig + NMI/ARI, `src/findings.py` sonuç cümleleri
- [x] Yunus: çeşitlilik ölçüleri (lig / grup / bağlı çift, yönsüz PR ile), Node2Vec 2B harita
- [x] Batuhan: sezon ayrımlı sızıntısız tahmin, özellik önemi, oyuncu–kulüp SimRank karşılaştırması
- [x] Tüm sayfalar gerçek sonuçları ve sonuç cümlesini gösteriyor
- [x] `tests/` 20 test geçiyor (örnek veri sayıları, temizleme, sızıntı, AppTest)

## Aşama 5 — Teslim (insan işi)
- [x] Rapor taslağı gerçek sayılarla: `docs/RAPOR.md` (herkes kendi bölümünü son hâline getirir)
- [ ] Hocadan kapsam onayı (48 kulüp)
- [ ] Sunum provası (sıra: PROJE_MIMARISI bölüm 8)
- [ ] Dal ana dala birleştirilir, GitHub'a gönderilir
