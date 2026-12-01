# Bursa'da ne oynuyor?

Bursa'daki sinema seanslarını ve tiyatro oyunlarını tek sayfada gösterir. Sayfa her sabah 07:00'de (İstanbul saati) GitHub Actions tarafından yeniden üretilir.

## Kaynaklar

| Kaynak | Ne geliyor |
|---|---|
| biletinial.com, sinema | Cinetime, Cinetech, Avşar, Venüs, Cine My, Cinekaraca vb. Bursa salonları (7 gün) |
| Paribu Cineverse | Bursa Podyumpark, Bursa Marka (7 gün) |
| biletinial.com, pek yakında | Önümüzdeki 2 ayda vizyona girecek filmler ("Yakında" şeridi) |
| biletinial.com, tiyatro | Şehir Tiyatrosu, Devlet Tiyatrosu ve özel tiyatro/stand-up gösterileri |
| biletinial.com, etkinlik | Yalnız başlığında çocuk/masal/kukla vb. geçenler |
| Osmangazi Belediyesi | Çocuk etkinlikleri ve atölyeleri |
| Nilüfer Belediyesi | Çocuk etkinlikleri ve atölyeleri |

**Çocuk sekmesi:** animasyon ve aile filmleri, çocuk oyunları (tür "Çocuk Oyunu" ya da "3-6" gibi yaş aralığı) ve yukarıdaki çocuk etkinlikleri. Belediye etkinlikleri başlık/kategorideki kelimelere göre seçilir, bu yüzden arada kaçan ya da fazladan gelen olabilir.

**Eksik:** Cinemaximum'un sitesine erişilemedi, bu yüzden onun seansları yok.

Bir kaynak okunamazsa sayfanın üstünde "Bugün alınamadı: …" yazar; diğer kaynaklar yine gösterilir.

## Elle çalıştırma

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m bursa_sahne.uret
.venv\Scripts\python -m http.server -d site
```

GitHub'da elle güncellemek için: `gh workflow run guncelle.yml`
