import test from "node:test";
import assert from "node:assert/strict";
import { kimlikYap, tmdbdenEser, listeSuz } from "../site/kutuphane-cekirdek.js";

test("kimlik ana sayfa içeriği için sade ve kararlı", () => {
  assert.equal(kimlikYap({ tip: "tiyatro", ad: "Düş Payı" }), "bs-tiyatro-dus-payi");
  assert.equal(kimlikYap({ tip: "sinema", ad: "Açlık Oyunları: Hasatta Gündoğumu" }), "bs-sinema-aclik-oyunlari-hasatta-gundogumu");
  assert.equal(kimlikYap({ tip: "sinema", ad: "Zor Baba 4", tmdb: 12 }), "tmdb-12");
});

test("TMDB detayı uygulamanın içerik biçimine çevrilir", () => {
  const e = tmdbdenEser({
    id: 7, title: "Yüzüklerin Efendisi", release_date: "2001-12-19", runtime: 178, overview: "Bir yüzük…",
    poster_path: "/abc.jpg", genres: [{ name: "Macera" }, { name: "Fantastik" }],
    credits: { crew: [{ job: "Director", name: "Peter Jackson" }, { job: "Writer", name: "X" }],
               cast: [{ name: "A" }, { name: "B" }, { name: "C" }, { name: "D" }, { name: "E" }, { name: "F" }] },
    videos: { results: [{ site: "Vimeo", key: "v", type: "Trailer" }, { site: "YouTube", key: "abcdefghijk", type: "Teaser" },
                        { site: "YouTube", key: "ABCDEFGHIJK", type: "Trailer" }] },
  });
  assert.equal(e.tmdb, 7);
  assert.equal(e.tip, "sinema");
  assert.equal(e.yil, "2001");
  assert.deepEqual(e.turler, ["Macera", "Fantastik"]);
  assert.equal(e.sure_dk, 178);
  assert.equal(e.afis, "https://image.tmdb.org/t/p/w500/abc.jpg");
  assert.equal(e.fragman, "ABCDEFGHIJK");
  assert.equal(e.kisiler, "Yönetmen: Peter Jackson · Oyuncular: A, B, C, D, E");
});

test("TMDB'de afiş, video ve ekip yoksa boş kalır", () => {
  const e = tmdbdenEser({ id: 1, title: "X", genres: [] });
  assert.equal(e.afis, "");
  assert.equal(e.fragman, "");
  assert.equal(e.kisiler, "");
  assert.equal(e.yil, "");
});

test("listeler süzülür ve sıralanır", () => {
  const k = [
    { kimlik: "a", favori: true, izledim: "2026-11-01", guncelleme: 1 },
    { kimlik: "b", favori: true, izledim: "", izleyecek: true, guncelleme: 3 },
    { kimlik: "c", favori: false, izledim: "2026-11-20", guncelleme: 2 },
  ];
  assert.deepEqual(listeSuz(k, "favori").map(x => x.kimlik), ["b", "a"]);
  assert.deepEqual(listeSuz(k, "izledim").map(x => x.kimlik), ["c", "a"]);
  assert.deepEqual(listeSuz(k, "izleyecek").map(x => x.kimlik), ["b"]);
});
