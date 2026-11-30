# Bursa Sinema & Tiyatro — Tasarım (kısa)

## Amaç
Bursa'da bugün ve önümüzdeki günlerde hangi film/oyunun nerede, saat kaçta oynadığını tek sayfada görmek. Kullanıcılar: Hazar ve birkaç arkadaşı, telefondan "ne oynuyor" diye bakmak için.

## Hedefler
- Sinema ve Tiyatro sekmeleri; tarih seçici (bugün, yarın, sonraki günler).
- Her film/oyun için: ad, tür (aksiyon, korku, komedi, dram…), süre, yaş sınırı, kısa konu; varsa yönetmen/oyuncular, yazar (tiyatro).
- Altında salon/sahne ve seans saatleri.
- Tür filtresi (önerim): üstte tür etiketleri, tıklayınca o türü gösterir.
- Her sabah otomatik güncellenir; okunamayan kaynak sayfada "bugün alınamadı" diye belirtilir, diğerleri gösterilir.

## Kapsam dışı
Bilet satışı, üyelik, yorum/puan, bildirim, mağaza uygulaması.

## Kaynaklar
- Sinema: Cinemaximum, Paribu Cineverse ve Bursa'daki diğer zincir/AVM salonları (hangileri çekilebiliyorsa).
- Tiyatro: Bursa Büyükşehir Şehir Tiyatrosu, Devlet Tiyatroları Bursa.
- Konu/tür bilgisi önce kaynağın kendi sayfasından; yoksa boş bırakılır.

## Yaklaşımlar
1. **GitHub Actions + GitHub Pages (seçilen):** Python betiği her sabah bulutta çalışır, sabit HTML üretir. Ücretsiz, bilgisayar kapalıyken de çalışır. Risk: bazı siteler bulut IP'lerini engelleyebilir → o kaynak 2. yolla çekilir.
2. Kendi bilgisayarında zamanlanmış görev: engellenme az, ama bilgisayar kapalıysa güncellenmez.
3. Claude planlı görevi: en az kod, ama her gün kullanım hakkı harcar ve sonuç tutarsız olabilir.

## Yapıcıya kalanlar
Her kaynağın nasıl okunacağı (HTML / sitenin kendi JSON uçları), sayfa görünümü, kaynak bazlı hata yönetimi. Sayfa adresinde "erp" geçmeyecek.
