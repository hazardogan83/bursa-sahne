// Kütüphanem: Google ile giriş, kişisel listeler (Firestore) ve TMDB'den film arama.
// Ana sayfa bu dosya yüklenemese de çalışır; index.html'deki el(), detayAc(), ciz() kullanılır.
import { initializeApp } from "https://www.gstatic.com/firebasejs/11.0.2/firebase-app.js";
import { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, signInWithRedirect, signOut }
  from "https://www.gstatic.com/firebasejs/11.0.2/firebase-auth.js";
import { getFirestore, collection, doc, onSnapshot, setDoc, deleteDoc }
  from "https://www.gstatic.com/firebasejs/11.0.2/firebase-firestore.js";
import { firebaseAyar } from "./firebase-ayar.js";
import { kimlikYap, tmdbdenEser, listeSuz } from "./kutuphane-cekirdek.js";

const TMDB = "https://bursa-sahne.pages.dev/3";  // TMDB aracısı (api.themoviedb.org Türkiye'den engelli)
const app = initializeApp(firebaseAyar);
const auth = getAuth(app), db = getFirestore(app);
const btn = document.getElementById("kutuphaneBtn");
let kullanici = null, kayitlar = new Map(), dinleyici = null;

// --- Giriş ---
async function girisYap() {
  const saglayici = new GoogleAuthProvider();
  try { await signInWithPopup(auth, saglayici); }
  catch (h) {
    if (/popup-blocked|operation-not-supported/.test(h.code)) await signInWithRedirect(auth, saglayici);
    else if (h.code !== "auth/popup-closed-by-user" && h.code !== "auth/cancelled-popup-request") alert("Giriş yapılamadı: " + h.message);
  }
}

onAuthStateChanged(auth, k => {
  kullanici = k;
  btn.textContent = k ? "Kütüphanem" : "Giriş yap";
  btn.hidden = false;
  dinleyici?.(); dinleyici = null; kayitlar = new Map();
  if (k) dinleyici = onSnapshot(collection(db, "kullanicilar", k.uid, "kayitlar"), s => {
    kayitlar = new Map(s.docs.map(d => [d.id, { kimlik: d.id, ...d.data() }]));
    yenile();
  });
  yenile();
});

btn.onclick = async () => { if (!kullanici) await girisYap(); if (auth.currentUser) kutuphaneAc(); };

function yenile() {
  try { window.ciz(); } catch {}  // veri henüz yüklenmediyse ciz hata verir; yüklenince zaten çizilecek
  if (acikDetay) acikDetay.kap.replaceChildren(...(kullanici ? [dugmeler(acikDetay.e)] : []));
  if (!kutu.hidden) kutuphaneCiz();
}

// --- Kayıt ---
function anlik(e) {
  const { seanslar, ...geri } = e;  // seanslar kütüphanede gereksiz
  return { tip: geri.tip, ad: geri.ad, afis: geri.afis || "", yil: geri.yil || "", turler: geri.turler || [],
           sure_dk: geri.sure_dk || null, yas: geri.yas || "", konu: geri.konu || "", kisiler: geri.kisiler || "",
           fragman: geri.fragman || "", tmdb: geri.tmdb || null };
}
async function kaydet(e, degisiklik) {
  if (e.tmdb && !e.konu) e = await tmdbDetay(e.tmdb);  // aramadan eklenene tam bilgiyi sakla
  const kimlik = kimlikYap(e);
  const onceki = kayitlar.get(kimlik) || {};
  const yeni = { ...anlik(e), favori: false, izledim: "", puan: 0, izleyecek: false, ...onceki, ...degisiklik, guncelleme: Date.now() };
  delete yeni.kimlik;
  const yol = doc(db, "kullanicilar", kullanici.uid, "kayitlar", kimlik);
  if (!yeni.favori && !yeni.izledim && !yeni.izleyecek) await deleteDoc(yol);
  else await setDoc(yol, yeni);
}
const durumu = e => kayitlar.get(kimlikYap(e)) || {};

// --- Düğmeler (kart, detay, kütüphane satırı) ---
const el = (...a) => window.el(...a);
function dugmeler(e) {
  const k = durumu(e);
  const d = (etiket, basili, ipucu, is) => {
    const b = el("button", { class: "kd", "aria-pressed": String(!!basili), title: ipucu }, etiket);
    b.onclick = ev => { ev.stopPropagation(); is(); };
    return b;
  };
  return el("div", { class: "kdugmeler" },
    d(k.favori ? "♥ Favori" : "♡ Favori", k.favori, "Favorilere ekle/çıkar", () => kaydet(e, { favori: !k.favori })),
    d(k.izledim ? `✓ İzledim${k.puan ? " · " + "★".repeat(k.puan) : ""}` : "✓ İzledim", k.izledim, "İzledim olarak işaretle",
      () => izledimSor(e)),
    d(k.izleyecek ? "🕒 Listede" : "🕒 İzleyeceğim", k.izleyecek, "İzleyeceklerime ekle/çıkar",
      () => kaydet(e, { izleyecek: !k.izleyecek })));
}
window.kartEki = (e, kap) => { if (kullanici) kap.append(dugmeler(e)); };
let acikDetay = null;
window.detayEki = (e, ic) => {
  const kap = el("div", {}, ...(kullanici ? [dugmeler(e)] : []));
  acikDetay = { e, kap };
  ic.append(kap);
};

// İzledim: tarih ve 0–5 yıldız
const pencere = document.createElement("dialog");
pencere.id = "izledimPencere";
document.body.append(pencere);
function izledimSor(e) {
  const k = durumu(e);
  let puan = k.puan || 0;
  const tarih = el("input", { type: "date", value: k.izledim || new Date().toLocaleDateString("sv-SE") });
  const yildizlar = el("div", { class: "yildizlar", role: "group", "aria-label": "Puan" });
  const ciz = () => yildizlar.replaceChildren(...[1, 2, 3, 4, 5].map(n => {
    const b = el("button", { type: "button", "aria-label": `${n} yıldız`, "aria-pressed": String(n <= puan) }, n <= puan ? "★" : "☆");
    b.onclick = () => { puan = puan === n ? 0 : n; ciz(); };
    return b;
  }));
  ciz();
  const kaydetBtn = el("button", { class: "ana" }, "Kaydet");
  const kaldirBtn = el("button", {}, "İzlemedim");
  const vazgec = el("button", {}, "Vazgeç");
  kaydetBtn.onclick = () => { kaydet(e, { izledim: tarih.value || new Date().toLocaleDateString("sv-SE"), puan, izleyecek: false }); pencere.close(); };
  kaldirBtn.onclick = () => { kaydet(e, { izledim: "", puan: 0 }); pencere.close(); };
  vazgec.onclick = () => pencere.close();
  pencere.replaceChildren(el("h3", {}, e.ad), el("label", {}, "İzleme tarihi ", tarih), yildizlar,
    el("div", { class: "pd" }, k.izledim ? kaldirBtn : null, vazgec, kaydetBtn));
  pencere.showModal();
}

// --- Kütüphane sayfası ---
const kutu = document.createElement("section");
kutu.id = "kutuphane"; kutu.hidden = true; kutu.setAttribute("role", "dialog"); kutu.setAttribute("aria-label", "Kütüphanem");
document.body.append(kutu);
let sekme = "favori", arama = "", sonuclar = [], aramaZamani = null;
const SEKMELER = [["favori", "Favoriler"], ["izledim", "İzlediklerim"], ["izleyecek", "İzleyeceklerim"]];

function kutuphaneAc() {
  kutu.hidden = false;
  document.body.style.overflow = "hidden";
  history.pushState({ kutuphane: true }, "");
  kutuphaneCiz();
}
addEventListener("popstate", ev => {
  if (kutu.hidden || ev.state?.kutuphane) return;  // detay sayfasından geri dönüldüyse kütüphane açık kalır
  kutu.hidden = true;
  document.body.style.overflow = "";
});

const metaYaz = e => [e.yil, (e.turler || []).join(", "),
  e.sure_dk ? `${Math.floor(e.sure_dk / 60) ? Math.floor(e.sure_dk / 60) + " sa " : ""}${e.sure_dk % 60} dk` : "", e.yas]
  .filter(Boolean).join(" · ");
const tarihYaz = iso => new Date(iso + "T12:00").toLocaleDateString("tr-TR", { day: "numeric", month: "short", year: "numeric" });

function satir(e, kayitli) {
  const afis = e.afis ? el("img", { src: e.afis, alt: "", loading: "lazy" }) : el("div", { class: "afissiz" });
  const ad = el("h2", { class: "ac", role: "button", tabindex: "0" }, e.ad);
  const ac = async () => { const t = e.tmdb && !e.konu ? await tmdbDetay(e.tmdb) : e; window.detayAc(t, metaYaz(t)); };
  ad.onclick = ac; afis.onclick = ac;
  const alt = kayitli && e.izledim
    ? el("p", { class: "meta" }, `İzledim: ${tarihYaz(e.izledim)}${e.puan ? " · " + "★".repeat(e.puan) + "☆".repeat(5 - e.puan) : ""}`) : null;
  return el("article", { class: "ksatir" }, afis, el("div", {}, ad, el("p", { class: "meta" }, metaYaz(e)), alt, dugmeler(e)));
}

async function tmdb(yol, param) {
  const r = await fetch(`${TMDB}${yol}?${new URLSearchParams({ language: "tr-TR", ...param })}`);
  if (!r.ok) throw new Error("TMDB " + r.status);
  return r.json();
}
async function tmdbDetay(id) {
  return tmdbdenEser(await tmdb(`/movie/${id}`, { append_to_response: "credits,videos", include_video_language: "tr,en,null" }));
}

function aramaYap(metin) {
  arama = metin.trim();
  clearTimeout(aramaZamani);
  if (!arama) { sonuclar = []; kutuphaneCiz(); return; }
  aramaZamani = setTimeout(async () => {
    const soru = arama;
    try {
      const j = await tmdb("/search/movie", { query: soru, include_adult: "false" });
      if (soru !== arama) return;
      sonuclar = j.results.slice(0, 20).map(f => ({ tmdb: f.id, tip: "sinema", ad: f.title, yil: (f.release_date || "").slice(0, 4),
        turler: [], afis: f.poster_path ? "https://image.tmdb.org/t/p/w185" + f.poster_path : "" }));
    } catch { sonuclar = null; }
    kutuphaneCiz();
  }, 350);
}

let aramaKutusu = null;
function kutuphaneCiz() {
  const geri = el("button", { class: "kgeri" }, "‹ Geri");
  geri.onclick = () => history.back();
  const cikis = el("button", { class: "kgeri" }, "Çıkış");
  cikis.onclick = async () => { await signOut(auth); history.back(); };
  const foto = kullanici?.photoURL?.startsWith("https://") ? el("img", { class: "kfoto", src: kullanici.photoURL, alt: "" }) : null;

  if (!aramaKutusu) {
    aramaKutusu = el("input", { type: "search", placeholder: "Film ara (eski ya da yeni)…", "aria-label": "Film ara" });
    aramaKutusu.oninput = () => aramaYap(aramaKutusu.value);
  }
  const govde = [];
  if (arama) {
    if (sonuclar === null) govde.push(el("p", { class: "bos" }, "Film araması şu an yapılamıyor."));
    else if (!sonuclar.length) govde.push(el("p", { class: "bos" }, "Sonuç yok."));
    else govde.push(...sonuclar.map(e => satir({ ...e, ...(kayitlar.get(kimlikYap(e)) || {}) }, false)));
  } else {
    const hepsi = [...kayitlar.values()];
    const sekmeler = el("div", { class: "mod", role: "group", "aria-label": "Liste" }, ...SEKMELER.map(([k, ad]) => {
      const b = el("button", { "aria-pressed": String(k === sekme) }, `${ad} (${hepsi.filter(x => x[k]).length})`);
      b.onclick = () => { sekme = k; kutuphaneCiz(); };
      return b;
    }));
    const liste = listeSuz(hepsi, sekme);
    govde.push(sekmeler, ...(liste.length ? liste.map(e => satir(e, true))
      : [el("p", { class: "bos" }, "Burası boş. Ana sayfadaki kartlardan ya da yukarıdaki aramadan ekleyebilirsin.")]));
  }
  kutu.replaceChildren(el("div", { class: "ic" },
    el("div", { class: "kbas" }, geri, el("h1", {}, "Kütüphanem"), el("div", { class: "kprofil" }, foto, cikis)),
    aramaKutusu, ...govde,
    el("p", { class: "atif" }, "Film bilgileri ve afişler TMDB'den alınır. Bu uygulama TMDB API'sini kullanır ancak TMDB tarafından onaylanmamıştır.")));
}
