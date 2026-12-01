# Kütüphanem Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Google ile giriş yapan kullanıcıya kendi film/oyun kütüphanesini (Favoriler, İzlediklerim, İzleyeceklerim) ve TMDB'den film aramayı eklemek; ana sayfa aynen kalır.

**Architecture:** Derleme yok. `site/kutuphane-cekirdek.js` saf fonksiyonlar (kimlik, TMDB→Eser dönüşümü, liste süzme), `site/kutuphane.js` Firebase (CDN ES modülü) + arayüz. `index.html` kart ve detay fonksiyonlarını `window.BS` ile dışarı açar; kart sonuna `window.BS.kartEki?.(e, makale)` çağrısı eklenir.

**Tech Stack:** Vanilla JS, Firebase JS SDK 11 (gstatic CDN), Firestore, TMDB API v3, `node --test`.

**Spec:** `docs/superpowers/specs/2026-12-01-kutuphane-design.md`

## Global Constraints
- Ana sayfa giriş olmadan aynen çalışır; Firebase/TMDB yüklenemezse yalnız kütüphane uyarı verir.
- Dışarıdan gelen metin yalnız `textContent` ile yazılır (innerHTML yok); URL'ler `https://` ile başlamalı.
- Firestore yolu `kullanicilar/{uid}/kayitlar/{kimlik}`; kural zaten yayında.
- Kimlik: TMDB filmi `tmdb-<id>`; ana sayfadan `bs-<tip>-<anahtar>` (anahtar: küçük harf, Türkçe harf sadeleştirilmiş, harf/rakam dışı `-`).
- TMDB `language=tr-TR`; sayfa altında TMDB atfı.

## Review Focus
- Giriş yapılmamışken kalp/İzledim düğmeleri görünmemeli, kütüphane düğmesi "Giriş yap" demeli.
- TMDB anahtarı boşken arama kutusu "anahtar yok" uyarısı vermeli, hata fırlatmamalı.
- Aynı film hem ana sayfadan hem TMDB'den eklenirse iki ayrı kayıt olur (kabul; not düşülür).
- Puan 0–5 dışı yazılamamalı; tarih boşsa bugünün tarihi kullanılmalı.
- Popup engellenirse (iOS ana ekran uygulaması) redirect ile giriş denenmeli.

---

### Task 1: Saf çekirdek fonksiyonlar + testleri

**Files:** Create `site/kutuphane-cekirdek.js`, `tests/kutuphane.test.mjs`

**Interfaces — Produces:**
- `kimlikYap(e: {tip, ad}) -> string` → `"bs-sinema-zor-baba-4"`
- `tmdbdenEser(film: TMDBDetay) -> Eser` (tip "sinema", ad=title, turler=genres adları, sure_dk=runtime, yil, konu=overview, kisiler="Yönetmen: … · Oyuncular: ilk 5", afis=`https://image.tmdb.org/t/p/w500`+poster_path, fragman=videos içinden site YouTube & type Trailer anahtarı, yoksa ilk YouTube)
- `listeSuz(kayitlar, liste: "favori"|"izledim"|"izleyecek") -> kayit[]` (izledim: tarih azalan; diğerleri guncelleme azalan)

- [ ] Testler: `kimlikYap({tip:"tiyatro", ad:"Düş Payı"}) === "bs-tiyatro-dus-payi"`; TMDB örnek nesnesinden fragman/kişiler/afiş beklenen; `listeSuz` sıralama ve süzme.
- [ ] `node --test tests/` → FAIL, sonra uygula → PASS. Commit.

### Task 2: index.html bağlantı noktaları

**Files:** Modify `site/index.html`
- [ ] `window.BS = { detayAc, el, kartEki: null }`; `kart()` dönüşünden önce `window.BS.kartEki?.(e, makale)`.
- [ ] Başlığa `<button id="kutuphaneBtn" hidden>` ve `<script type="module" src="kutuphane.js">`.
- [ ] `detayAc` mevcut haliyle TMDB'den gelen Eser'i gösterebilmeli (yil meta'ya eklenir).

### Task 3: kutuphane.js — giriş, kayıt, arayüz

**Files:** Create `site/kutuphane.js`, `site/tmdb-ayar.js`
- [ ] Firebase init (`firebase-ayar.js`), `onAuthStateChanged`; giriş `signInWithPopup`, popup hatasında `signInWithRedirect`.
- [ ] `onSnapshot(kayitlar)` ile bellekte harita; kart eki: ♥ ve ✓ düğmeleri (aria-pressed), tıklanınca `setDoc(..., {merge:true})` ile anlık kopya.
- [ ] Kütüphane katmanı (detay katmanı gibi, history ile): arama kutusu (TMDB `search/movie`, 350 ms gecikme), üç liste sekmesi, kayıt satırı (afiş, ad, meta, ♥, ✓ tarih + yıldız, 🕒 izleyecek, sil).
- [ ] "İzledim"e basınca tarih (varsayılan bugün) ve 0–5 yıldız soran küçük pencere.
- [ ] Profil: foto + "Çıkış".
- [ ] sw.js önbellek sürümü artırılır.

### Task 4: Doğrulama ve yayın
- [ ] `node --test tests/` ve `pytest` yeşil; tarayıcıda giriş yapılmamış ana sayfa değişmemiş; kütüphane katmanı açılıyor; TMDB anahtarı gelince arama ve detay deneniyor.
- [ ] Commit, push, iş akışı.
