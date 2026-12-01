"""biletinial.com: Bursa sinemaları (Cinetime vb.) ve Bursa'daki tiyatro oyunları."""
import json
import re
from datetime import date, timedelta

from bs4 import BeautifulSoup

from bursa_sahne.kaynaklar import EN_UZUN_ARALIK, cocuga_uygun, getir, gun_araligi, her_birini_dene, link_ekle, yas_araligi
from bursa_sahne.model import Eser, Seans

KOK = "https://biletinial.com"
BURSA = "11"  # biletinial şehir kimliği


def liste_linkleri(html: str, tip: str) -> list[str]:
    return sorted(set(re.findall(rf'href="(/tr-tr/{tip}/[^"#?/]+)"', html)))


def _ld(soup) -> list[dict]:
    for s in soup.find_all("script", type="application/ld+json"):
        veri = json.loads(s.string)
        return veri if isinstance(veri, list) else [veri]
    return []


def _konu(soup) -> str:
    kutu = soup.find(id="event-card-v2-about")
    if not kutu:
        return ""
    metin = kutu.get_text("\n").split("KÜNYE")[0]
    satirlar = [s.strip() for s in metin.splitlines() if s.strip() and "bilet" not in s.lower()]
    return " ".join(satirlar)


def _kisiler(soup) -> str:
    parcalar = []
    for grup, roller in (("crew", ("Yazar", "Yönetmen")), ("actor", None)):
        kutu = soup.find(attrs={"data-cast-group": grup})
        if not kutu:
            continue
        kisiler = [(" ".join(p.strong.get_text().split()), p.small.get_text(strip=True) if p.small else "")
                   for p in kutu.select("a.cast-v2__person") if p.strong]
        if roller:
            for rol in roller:
                adlar = [ad for ad, r in kisiler if r == rol]
                if adlar:
                    parcalar.append(f"{rol}: {', '.join(adlar)}")
        elif kisiler:
            parcalar.append("Oyuncular: " + ", ".join(ad for ad, _ in kisiler[:5]))
    return " · ".join(parcalar)


def detay_ayristir(html: str, tip: str) -> tuple[Eser, str]:
    soup = BeautifulSoup(html, "html.parser")
    ld = _ld(soup)
    bilgi = {dt.get_text(strip=True): dt.find_next_sibling("dd").get_text(strip=True)
             for dt in soup.select("dl.event-card-v2__facts dt") if dt.find_next_sibling("dd")}
    tur = bilgi.get("Film Türü") or bilgi.get("Etkinlik Türü") or ""
    sure = re.search(r"\d+", bilgi.get("Süre", ""))
    baslik = soup.find(id="event-card-v2-title")
    fragman = re.search(r"youtube\.com/(?:embed/|watch\?v=)([\w-]{11})", html)
    e = Eser(
        tip=tip,
        ad=(ld[0]["name"] if ld else baslik.get_text()).strip(),
        turler=[t.strip() for t in tur.split(",") if t.strip()],
        sure_dk=int(sure.group()) if sure else None,
        yas=bilgi.get("Yaş Sınırı", ""),
        konu=_konu(soup),
        kisiler=_kisiler(soup),
        afis=ld[0].get("image", "") if ld else "",
        fragman=fragman.group(1) if fragman else "",
    )
    for olay in ld:
        yer = olay.get("location") or {}
        adres = yer.get("address") or {}
        bursada = "Bursa" in adres.get("addressLocality", "") + adres.get("addressRegion", "")
        if olay.get("startDate") and bursada:
            e.seanslar.append(Seans(olay["startDate"][:10], olay["startDate"][11:16], yer["name"].strip()))
    event_id = re.search(r"var eventId = (\d+);", html)
    return e, event_id.group(1) if event_id else ""


def tarihler(html: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r'data-date="(\d{4}-\d\d-\d\d)"', html)))


def seanslar_ayristir(html: str, tarih: str) -> list[Seans]:
    soup = BeautifulSoup(html, "html.parser")
    seanslar = []
    for sinema in soup.select(".yn_cinema"):
        mekan = " ".join(sinema.select_one(".yn_cinema_info_titleh2").get_text().split())
        for b in sinema.select(".yn_cinema_salon_info button"):
            saat = b.get_text(strip=True)
            if re.fullmatch(r"\d\d:\d\d", saat):
                seanslar.append(Seans(tarih, saat, mekan))
    return seanslar


def _film(link: str) -> Eser:
    e, eid = detay_ayristir(getir(KOK + link), "sinema")
    ilk, son = gun_araligi()
    gunler = tarihler(getir(f"{KOK}/details/GetDateListForCity?eventId={eid}&langId=1&cityId={BURSA}", xhr=True))
    for t in (g for g in gunler if ilk <= g <= son):
        e.seanslar += seanslar_ayristir(getir(f"{KOK}/dynamic/get_seances/{eid}/{BURSA}/{t}/1/tr", xhr=True), t)
    return link_ekle(e, KOK + link)


def cek_sinema() -> list[Eser]:
    return her_birini_dene(liste_linkleri(getir(f"{KOK}/tr-tr/sinema/bursa"), "sinema"), _film)


def cek_tiyatro() -> list[Eser]:
    linkler = liste_linkleri(getir(f"{KOK}/tr-tr/tiyatro/bursa"), "tiyatro")
    return her_birini_dene(linkler, lambda link: link_ekle(detay_ayristir(getir(KOK + link), "tiyatro")[0], KOK + link))


def _cocuk_etkinligi(link: str) -> Eser | None:
    e, _ = detay_ayristir(getir(KOK + link), "etkinlik")
    if not cocuga_uygun(f"{e.ad} {' '.join(e.turler)}"):
        return None
    e.yas = e.yas or yas_araligi(e.konu)
    return link_ekle(e, KOK + link)


def cek_etkinlik() -> list[Eser]:
    linkler = liste_linkleri(getir(f"{KOK}/tr-tr/etkinlik/bursa"), "etkinlik")
    return [e for e in her_birini_dene(linkler, _cocuk_etkinligi) if e]


def yakinda_linkleri(html: str, ilk: str, son: str) -> list[tuple[str, str]]:
    """Pek Yakında sayfası: (link, vizyon tarihi), yalnız ilk < tarih <= son."""
    kartlar = re.findall(r'class="coming-card" href="(/tr-tr/sinema/[^"#?]+)".*?<time datetime="(\d{4}-\d\d-\d\d)"',
                         html, re.S)
    return list(dict.fromkeys((l, t) for l, t in kartlar if ilk < t <= son))


def _yakinda(lt: tuple[str, str]) -> Eser:
    link, vizyon = lt
    e, _ = detay_ayristir(getir(KOK + link), "sinema")
    e.seanslar, e.vizyon, e.link = [], vizyon, KOK + link
    return e


def cek_yakinda() -> list[Eser]:
    ilk = gun_araligi()[0]
    son = (date.fromisoformat(ilk) + timedelta(days=EN_UZUN_ARALIK)).isoformat()
    return her_birini_dene(yakinda_linkleri(getir(f"{KOK}/tr-tr/pek-yakinda"), ilk, son), _yakinda)
