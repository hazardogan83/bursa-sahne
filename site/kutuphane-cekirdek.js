// Kütüphanenin saf fonksiyonları: tarayıcıya ve Firebase'e bağımlı değil, node --test ile sınanır.

const TR = { ç: "c", ğ: "g", ı: "i", İ: "i", ö: "o", ş: "s", ü: "u", â: "a", î: "i", û: "u" };

export function kimlikYap(e) {
  if (e.tmdb) return `tmdb-${e.tmdb}`;
  const ad = e.ad.toLocaleLowerCase("tr").replace(/[çğıİöşüâîû]/g, h => TR[h])
    .normalize("NFKD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  return `bs-${e.tip}-${ad}`;
}

export function tmdbdenEser(f) {
  const ekip = f.credits?.crew || [], oyuncu = f.credits?.cast || [];
  const yonetmen = ekip.filter(k => k.job === "Director").map(k => k.name);
  const parcalar = [];
  if (yonetmen.length) parcalar.push("Yönetmen: " + yonetmen.join(", "));
  if (oyuncu.length) parcalar.push("Oyuncular: " + oyuncu.slice(0, 5).map(k => k.name).join(", "));
  const yt = (f.videos?.results || []).filter(v => v.site === "YouTube" && /^[\w-]{11}$/.test(v.key));
  return {
    tmdb: f.id,
    tip: "sinema",
    ad: f.title || f.original_title || "",
    yil: (f.release_date || "").slice(0, 4),
    turler: (f.genres || []).map(g => g.name),
    sure_dk: f.runtime || null,
    yas: "",
    konu: f.overview || "",
    kisiler: parcalar.join(" · "),
    afis: f.poster_path ? "https://image.tmdb.org/t/p/w500" + f.poster_path : "",
    fragman: (yt.find(v => v.type === "Trailer") || yt[0])?.key || "",
  };
}

export function listeSuz(kayitlar, liste) {
  const s = kayitlar.filter(k => k[liste]);
  return liste === "izledim"
    ? s.sort((a, b) => b.izledim.localeCompare(a.izledim))
    : s.sort((a, b) => (b.guncelleme || 0) - (a.guncelleme || 0));
}
