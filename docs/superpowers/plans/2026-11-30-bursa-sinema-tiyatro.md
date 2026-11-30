# Bursa Sinema & Tiyatro Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Bursa'daki sinema seanslarını ve tiyatro oyunlarını her sabah toplayıp tek bir mobil uyumlu sayfada gösteren statik site.

**Architecture:** Her kaynak için bir modül `cek() -> list[Eser]` döndürür. `uret.py` hepsini çalıştırır, hata vereni atlayıp not eder, aynı adlı eserleri birleştirir, `site/veri.json` yazar. `site/index.html` JSON'u okuyup sekme/tarih/tür filtresiyle çizer. GitHub Actions her sabah çalıştırıp GitHub Pages'e yayınlar.

**Tech Stack:** Python 3.11+, requests, beautifulsoup4, pytest; düz HTML/CSS/JS (çerçeve yok).

**Spec:** `docs/superpowers/specs/2026-11-30-bursa-sinema-tiyatro-design.md`

## Global Constraints

- Kapsam dışı: bilet satışı, üyelik, yorum/puan, bildirim.
- "Bugün" ve tarihler Europe/Istanbul saatine göre (Actions UTC çalışır).
- Okunamayan kaynak sayfada "bugün alınamadı" olarak listelenir; diğerleri yine gösterilir.
- Eksik bilgi (konu, tür, süre…) boş kalır, uydurulmaz.
- Site adresinde "erp" geçmez. Arayüz dili Türkçe.
- Yeni bağımlılık yalnız requests, beautifulsoup4, pytest.

## Review Focus

1. Aynı film iki zincirde farklı yazılmış ("GLADYATÖR III" / "Gladyatör 3") → tek kart altında birleşmeli (Task 2 `test_ayni_film_birlesir`).
2. Bir kaynak hata veriyor / site yapısı değişmiş → çökmemeli, `alinamayan` listesinde görünmeli (Task 2 `test_hatali_kaynak_atlanir`).
3. Seçilen günde hiç seans yok → boş liste değil "Bu gün için seans yok" mesajı (Task 3).
4. Actions UTC'de 00:00–03:00 arası çalışırsa "bugün" bir gün geri kayar → `bugun()` İstanbul saatini kullanmalı (Task 2 `test_bugun_istanbul`).
5. Kaynak geçmiş tarihli seans döndürür → bugünden önceki seanslar atılmalı (Task 2 `test_gecmis_seans_atilir`).

---

## Veri modeli (tüm görevler)

```python
# bursa_sahne/model.py
from dataclasses import dataclass, field

@dataclass
class Seans:
    tarih: str   # "YYYY-MM-DD"
    saat: str    # "HH:MM"
    mekan: str   # "Cinemaximum Korupark", "Tayyare Kültür Merkezi"

@dataclass
class Eser:
    tip: str                 # "sinema" | "tiyatro"
    ad: str
    turler: list[str] = field(default_factory=list)   # ["Aksiyon", "Korku"]
    sure_dk: int | None = None
    yas: str = ""            # "13+", "Genel İzleyici"
    konu: str = ""
    kisiler: str = ""        # yönetmen/oyuncular veya yazar/yönetmen
    afis: str = ""           # görsel URL, varsa
    seanslar: list[Seans] = field(default_factory=list)
```

### Task 1: Proje iskeleti + model

**Files:**
- Create: `bursa_sahne/__init__.py`, `bursa_sahne/model.py`, `requirements.txt`, `.gitignore`, `tests/__init__.py`

- [ ] `git init`, `requirements.txt` (requests, beautifulsoup4, pytest), venv kur.
- [ ] `model.py` yukarıdaki gibi yaz.
- [ ] Run: `python -c "import bursa_sahne.model"` → hata yok.
- [ ] Commit: `chore: proje iskeleti ve veri modeli`

### Task 2: Birleştirme ve üretim (`uret.py`)

**Files:**
- Create: `bursa_sahne/uret.py`, `tests/test_uret.py`

**Interfaces:**
- Consumes: `Eser`, `Seans`
- Produces:
  - `bugun() -> date` (Europe/Istanbul, `zoneinfo`)
  - `anahtar(ad: str) -> str` — küçük harf (Türkçe İ/ı dahil), noktalama silinir, roma rakamı II/III → 2/3, boşluk sadeleşir
  - `birlestir(eserler: list[Eser]) -> list[Eser]` — aynı `(tip, anahtar(ad))` tek Eser; seanslar birleşir, boş alanlar diğerinden dolar; seans sırası (tarih, saat, mekan)
  - `topla(kaynaklar: dict[str, Callable[[], list[Eser]]], gun: date) -> dict` → `{"guncelleme": ISO zaman, "alinamayan": [ad...], "eserler": [asdict(...)]}`; her kaynak try/except, hatada adı `alinamayan`a; `gun`den önceki seanslar atılır
  - `main()` → `KAYNAKLAR` (Task 4–5 doldurur) ile `topla`, `site/veri.json` yazar (UTF-8, `ensure_ascii=False`)

- [ ] Testleri yaz:
  - `test_ayni_film_birlesir`: "GLADYATÖR III" (Cinemaximum, 1 seans) + "Gladyatör 3" (Cineverse, 1 seans, konu dolu) → 1 Eser, 2 seans, konu dolu.
  - `test_tiyatro_ve_sinema_ayni_ad_birlesmez`: aynı ad farklı `tip` → 2 Eser.
  - `test_hatali_kaynak_atlanir`: `{"a": lambda: [eser], "b": lambda: 1/0}` → `alinamayan == ["b"]`, 1 eser.
  - `test_gecmis_seans_atilir`: gun=2026-12-01, seanslar 11-30 ve 12-01 → yalnız 12-01; seansı kalmayan eser listeden düşer.
  - `test_bugun_istanbul`: `bugun()` == `datetime.now(ZoneInfo("Europe/Istanbul")).date()`.
- [ ] Run: `pytest tests/test_uret.py -v` → FAIL.
- [ ] Uygula.
- [ ] Run: `pytest tests/test_uret.py -v` → PASS.
- [ ] Commit: `feat: kaynak birleştirme ve veri.json üretimi`

### Task 3: Sayfa (`site/index.html`)

**Files:**
- Create: `site/index.html` (CSS+JS içinde), `tests/ornek_veri.json` (elle, 2 film 1 oyun, farklı günler)

**Interfaces:**
- Consumes: `veri.json` biçimi (Task 2)

- [ ] Sayfa: üstte [Sinema] [Tiyatro] sekmesi; tarih seçici (veri içindeki günler, ilk açılış bugün, "Bugün/Yarın/gün adı" etiketli); tür etiketleri (seçili sekme+günde geçen türlerden, çoklu değil tek seçim, "Tümü" varsayılan).
- [ ] Kart: afiş (varsa), ad, türler · süre · yaş, konu (3 satır, dokununca açılır), kişiler; altında mekan başına saatler.
- [ ] Boş durum: "Bu gün için seans yok."; `alinamayan` doluysa üstte ince uyarı: "Bugün alınamadı: …"; altta "Son güncelleme: …".
- [ ] Mobil öncelikli, Arial değil sistem fontu serbest; tema açık.
- [ ] Doğrula: `ornek_veri.json`'u `site/veri.json`'a kopyala, `python -m http.server -d site`, tarayıcıda sekme/tarih/tür/boş gün/uyarı çalışıyor (ekran görüntüsü).
- [ ] Commit: `feat: mobil sayfa`

### Task 4: Sinema kaynakları

**Files:**
- Create: `bursa_sahne/kaynaklar/__init__.py`, `bursa_sahne/kaynaklar/cinemaximum.py`, `bursa_sahne/kaynaklar/cineverse.py`, `tests/fixtures/<kaynak>_*.html|json`, `tests/test_kaynaklar.py`
- Modify: `bursa_sahne/uret.py` (`KAYNAKLAR`a ekle)

**Interfaces:**
- Produces: her modülde `cek() -> list[Eser]` (tip="sinema"), yalnız Bursa salonları.

- [ ] Keşif: her sitenin Bursa salon listesi, seans ve film detay verisinin nereden geldiğini bul (tercih: sitenin kendi JSON uçları; yoksa HTML). Bulduğun URL'leri modül başına yorumla. Bulut IP'den engelleniyorsa not et (Task 6'daki yedek yol).
- [ ] Gerçek yanıtları `tests/fixtures/`a kaydet; ayrıştırmayı `ayristir(ham) -> list[Eser]` olarak ayır, `cek()` yalnız indirip `ayristir` çağırır.
- [ ] Test (kaynak başına): `test_<kaynak>_ayristir` fixture → en az 1 Eser, her seansın `mekan`ı "Bursa"daki bir salon, `saat` `HH:MM`, `tarih` `YYYY-MM-DD`; en az bir eserde `turler` ve `konu` dolu.
- [ ] Run: `pytest tests/test_kaynaklar.py -v` → PASS.
- [ ] Diğer Bursa salonları (ör. AVM bağımsız salonları) için aynı kalıpla modül ekle — erişilebilenler; erişilemeyenleri README'de listele.
- [ ] Run: `python -m bursa_sahne.uret` → `site/veri.json` gerçek veriyle dolu.
- [ ] Commit: `feat: sinema kaynakları`

### Task 5: Tiyatro kaynakları

**Files:**
- Create: `bursa_sahne/kaynaklar/sehir_tiyatrosu.py`, `bursa_sahne/kaynaklar/devlet_tiyatrolari.py`, fixture'lar
- Modify: `tests/test_kaynaklar.py`, `bursa_sahne/uret.py`

- [ ] Task 4 ile aynı adımlar, tip="tiyatro"; Devlet Tiyatroları'ndan yalnız Bursa sahneleri. `kisiler` = yazar/yönetmen; `turler` sitede yoksa boş.
- [ ] Commit: `feat: tiyatro kaynakları`

### Task 6: Otomatik güncelleme ve yayın

**Files:**
- Create: `.github/workflows/guncelle.yml`, `README.md`

- [ ] Workflow: `schedule: cron "0 4 * * *"` (07:00 İstanbul) + `workflow_dispatch`; Python kur, `pip install -r requirements.txt`, `pytest`, `python -m bursa_sahne.uret`, `site/` klasörünü `actions/upload-pages-artifact` + `actions/deploy-pages` ile yayınla.
- [ ] GitHub'da özel olmayan (Pages ücretsiz için public) depo `bursa-sahne` oluştur, push, Pages kaynağını "GitHub Actions" yap. **Depo oluşturma ve herkese açık yapma için kullanıcıdan onay al.**
- [ ] Elle çalıştır (`gh workflow run guncelle.yml`), bitince Pages adresini telefonda aç; `alinamayan` boşsa tamam. Bir kaynak bulut IP'den engelleniyorsa README'ye yaz ve kullanıcıya yedek yolu (kendi bilgisayarında zamanlanmış görev) öner.
- [ ] README: adres, kaynaklar, elle güncelleme komutu.
- [ ] Commit + push: `ci: günlük güncelleme ve yayın`
