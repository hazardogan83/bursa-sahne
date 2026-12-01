# Kütüphanem: kişisel film/oyun kütüphanesi — tasarım

## Amaç ve neden
Bursa Sahne'yi kullanan birkaç arkadaş, Google ile giriş yapıp kendine özel bir sayfada izlediklerini, favorilerini ve
izlemek istediklerini tutabilsin. Eski ya da yeni her film aranabilsin ve bilgisine (konu, oyuncular, fragman)
ulaşılabilsin. Ana konu yine Bursa'daki sinema, tiyatro ve çocuk gösterimleri; kütüphane bunun yanında bir ek.

## Hedefler
- "Google ile giriş", tek dokunuş.
- Üç liste: **Favoriler**, **İzlediklerim** (izleme tarihi + isteğe bağlı 1–5 yıldız), **İzleyeceklerim**.
- Ana sayfadaki her kartta (film, oyun, etkinlik) giriş yapınca kalp ve "İzledim" işareti.
- Kütüphane sayfasında her filmi arama (eski/yeni); sonuç, mevcut detay sayfasında açılır.
- Liste telefonda ve bilgisayarda aynı görünür.

## Hedef dışı (şimdilik)
- Arkadaşlar arası paylaşım. Veri modeli buna engel olmayacak, ama bu işte yapılmayacak.
- Dizi, kitap vb.; yorum yazma; öneri sistemi.

## Bozulmaması gerekenler (anti-goals)
- Ana sayfa giriş yapmadan da aynen çalışır; giriş hiçbir şeyi zorunlu kılmaz.
- Biri başkasının listesini göremez ve değiştiremez.
- Firebase veya TMDB çökerse ana sayfa yine açılır, yalnız kütüphane kısmı uyarı verir.

## Yaklaşımlar
1. **Firebase (Google girişi + Firestore) + TMDB ile film arama** — seçilen. Kullanıcı Firebase'i ERP'den tanıyor,
   ücretsiz kota yeterli, paylaşım sonra yalnız güvenlik kuralıyla açılabilir.
2. Supabase — aynı işi görür, kullanıcı için yeni araç, avantajı yok.
3. Hesapsız, tarayıcıda saklanan liste — telefon değişince kaybolur, "giriş" isteğini karşılamaz.

## Kararlar
- **Kayıt yeri:** Firestore, `kullanicilar/{uid}/kayitlar/{kimlik}`. Kural: yalnız `request.auth.uid == uid` okur/yazar.
- **Kayıt kimliği:** TMDB filmi için `tmdb-<id>`; ana sayfadan eklenen oyun/etkinlik/film için `bs-<tip>-<anahtar(ad)>`.
- **Kayıt alanları:** `tip`, `ad`, `afis`, `yil`, `turler`, `konu`, `kisiler`, `fragman`, `favori` (bool),
  `izledim` ("YYYY-MM-DD" veya boş), `puan` (0–5), `izleyecek` (bool), `guncelleme`. Bilgilerin o anki kopyası
  saklanır; böylece vizyondan kalkan oyun da kütüphanede bilgisiyle kalır.
- **Film arama ve bilgi:** TMDB API, `language=tr-TR`; detay için `credits` ve `videos` birlikte çekilir.
  YouTube fragmanı mevcut detay sayfasındaki oynatıcıyla gösterilir. TMDB'nin istediği atıf sayfanın altına yazılır.
- **Sayfa yapısı:** Derleme adımı yok. Firebase JS SDK, CDN'den ES modülü olarak yüklenir; kütüphane kodu ayrı
  `site/kutuphane.js` dosyasında. Ana sayfa başlığına "Kütüphanem / Giriş yap" düğmesi; kütüphane, detay sayfası gibi
  tam ekran bir katman olarak açılır (geri tuşu kapatır).
- **Anahtarlar:** Firebase web yapılandırması ve TMDB anahtarı istemcide durur (bu servislerde olağan; güvenliği
  Firestore kuralları sağlar). Firebase'de yetkili alan yalnız `hazardogan83.github.io` (ve geliştirme için localhost).

## Kullanıcının yapacakları (benim yapamayacaklarım)
- Firebase'de yeni proje açmak, Google girişini ve Firestore'u etkinleştirmek, web uygulaması ekleyip yapılandırmayı vermek.
- TMDB'de ücretsiz hesap açıp API anahtarı almak.
Adımları tek tek yazacağım.

## Bilinen risk
- iPhone'da ana ekrana eklenmiş uygulamada Google giriş penceresi sorun çıkarabilir. Önce açılır pencereyle denenecek;
  sorun olursa Safari'de giriş yapma yönlendirmesi eklenecek.

## Kurucuya bırakılanlar
- Kütüphane sayfasının ayrıntılı görünümü (mevcut kart ve renk diliyle).
- Puan ve tarih girişinin nasıl sorulduğu (küçük bir açılır pencere yeterli).
