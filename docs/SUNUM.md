# Sunum metni ve hoca onayı

## Hocaya gönderilecek kapsam mesajı (kopyala-yapıştır)

> Hocam merhaba, BLM4150 Grup 11 (PageRank FC) olarak önerimizdeki kapsamı iki ağla karşılıyoruz.
> Geniş ağda beş sezonda 8 ligde (İngiltere, İspanya, İtalya, Almanya, Fransa, Türkiye, Portekiz, Hollanda) oynamış
> kulüpler ve onlarla transfer yapan kulüpler var: 714 kulüp, 9.982 kulüp kenarı; oyuncu, lig ve ülkelerle 7.318 düğüm, 32.360 kenar.
> Ayrıntılı analizleri ise okunabilir olması için bu liglerin kadro değeri en yüksek 84 kulübünde yaptık
> (2021/22–2025/26, 1.859 transfer). Toplam düğüm sayısı önerideki 10.000–15.000 tahmininin altında kaldı.
> Bu kapsam için onayınızı rica ederiz. Saygılarımızla.

## Prova metni (her kişi ~2 dk, sıra bölüm 8)

**1. Muhammet — problem, veri, PageRank**
- "Kulüpler arası transferleri bir ağ olarak inceledik: düğüm kulüp, ok satan→alan."
- Veri: Transfermarkt, 8 lig, 84 kulüp, 1.859 transfer, 5 sezon. Kiralık dönüşlerini sildik, yoksa kiralıklar iki kez sayılırdı.
- Ana ağ heterojen: oyuncu, kulüp, lig, ülke. Geniş ağda 714 kulüp ve 32.360 kenar var.
- PageRank: önemli kulüplerden oyuncu alan kulüp önemlidir. Sayıya göre Fenerbahçe, bonservise göre Chelsea önde.
- Mesaj: bonservis PageRank'i kadro değeriyle uyuşuyor (ρ=0,90), transfer sayısı uyuşmuyor (ρ=0,09).
- Olası soru: "Neden Türk kulüpleri önde?" → Az satış yapan Süper Lig kulüpleri puanlarını az kulübe böler; bu puan Fenerbahçe'ye akar.

**2. Selami — Louvain ve köprüler**
- Louvain modülerliği artıracak şekilde kulüpleri gruplar: 6 grup, Q=0,24 (20 seed'de 0,22–0,24).
- Gruplar liglerle büyük ölçüde aynı (NMI=0,69). Fransız kulüpleri 4 gruba dağılıyor, Süper Lig ile Portekiz aynı grupta.
- Betweenness: en büyük köprü Fenerbahçe, sonra Galatasaray ve Benfica.
- Olası soru: "Q neden düşük?" → Transferlerin %66'sı lig dışı; ağ çok bağlı (çap 3).

**3. Yunus — DivRank ve Node2Vec**
- Derece dağılımı: çoğu kulübün 20–39 ortağı var; geniş ağda az sayıda kulüp çok ortaklı.
- DivRank'te puan o an güçlü komşuya akar; her bölgede bir lider kalır.
- İlk 10'da bağlı çift: yönsüz PageRank 35, DivRank 7; lig sayısı 6 → 8 (bütün ligler).
- Adil karşılaştırma: DivRank yönsüz ağda çalıştığı için PageRank'i de yönsüz ağda hesapladık.
- Node2Vec: rastgele yürüyüşlerde birlikte geçen kulüpler yakın vektör alır; aynı ligdekiler daha yakın (0,51'e 0,34).

**4. Batuhan — SimRank ve tahmin**
- SimRank: benzer kulüplerden oyuncu alan kulüpler benzerdir. Oyuncu ağında Chelsea–Strasbourg (aynı sahip) öne çıkıyor.
- Tahmin: 21–24 ile eğit, 24/25'i bil; 22–25 ile 25/26'yı test et. Özellikler her seferinde sadece geçmiş sezonlardan hesaplandı.
- Random Forest ROC-AUC 0,690 / AP 0,206; sadece Adamic-Adar 0,662 / 0,166; rastgele AP 0,103.
- Dürüst bulgu: hiç transfer yapmamış çiftlerde basit yöntem önde (0,651'e 0,625).
- Olası soru: "Sızıntı var mı?" → Yok, testle kontrol ediliyor (`test_no_leakage`).

**5. Selami — canlı demo**
- `streamlit run app/Ana_Sayfa.py` → sol menüden Galatasaray seç → Kulüp Kartı (dört algoritmadaki sırası, benzer kulüpler, olası transferler). Benzerlik ve Tahmin sayfasında iki kulüp seç (Juventus–Man City: puan 0,57, 49. sıra, yeni bağların birincisi). Sonra sezonu 25/26 yap, son olarak Ağın Tamamı sayfasını aç.
- Yedek: internet/bilgisayar sorununa karşı her sayfanın ekran görüntüsü alınmış olsun.

## Prova kontrol listesi
- [ ] Herkes kendi bölümünü süre tutarak bir kez anlattı
- [ ] Herkes bir başkasının algoritmasını da anlatabiliyor (Selami→Yunus, Yunus→Batuhan, Batuhan→Muhammet, Muhammet→Selami)
- [ ] Demo bilgisayarında `python run_all.py` ve arayüz çalıştı
