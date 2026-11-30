"""Paribu Cineverse: Bursa salonları."""
import re

from bs4 import BeautifulSoup

from bursa_sahne.kaynaklar import GUN_SAYISI, getir, link_ekle
from bursa_sahne.model import Eser, Seans

KOK = "https://www.paribucineverse.com/sinemalar/"
SALONLAR = ["bursa-podyum", "sur-yapi-marka"]


def tarihler(html: str) -> list[str]:
    gunler = re.findall(r'data-full-date-reverse="(\d\d)-(\d\d)-(\d{4})"', html)
    return list(dict.fromkeys(f"{y}-{a}-{g}" for g, a, y in gunler))


def _dakika(metin: str) -> int | None:
    m = re.search(r"(?:(\d+)\s*sa)?\s*(\d+)\s*dk", metin)
    return int(m.group(1) or 0) * 60 + int(m.group(2)) if m else None


def _yas(blok) -> str:
    for img in blok.select(".icons-detail img"):
        src = img.get("src", "")
        m = re.search(r"/(\d+)plus\.", src)
        if m:
            return m.group(1) + "+"
        if "genel" in src:
            return "Genel İzleyici"
    return ""


def ayristir(html: str, tarih: str) -> list[Eser]:
    soup = BeautifulSoup(html, "html.parser")
    eserler = []
    for blok in soup.select(".item-list-detail"):
        ad = blok.select_one("h3.movieName")
        if not ad:
            continue
        bilgi = blok.select_one(".film-infos")
        saatler = {}  # masaüstü/mobil kopyaları tekilleştirir
        for a in blok.select("a.cinema-list-item"):
            saatler[a.get_text(strip=True)] = "Paribu Cineverse " + a.get("data-cinema-title", "").strip()
        afis = blok.select_one("img.cinema-detail-movie-banner")
        eserler.append(Eser(
            tip="sinema",
            ad=ad.get_text(strip=True),
            turler=[t.strip() for t in (bilgi.get("data-genre", "") if bilgi else "").split(",") if t.strip()],
            sure_dk=_dakika(bilgi.get_text(" ")) if bilgi else None,
            yas=_yas(blok),
            afis=afis.get("src", "") if afis else "",
            seanslar=[Seans(tarih, s, m) for s, m in saatler.items() if re.fullmatch(r"\d\d:\d\d", s)],
        ))
    return eserler


def cek() -> list[Eser]:
    eserler = []
    for salon in SALONLAR:
        ilk = getir(KOK + salon)
        for i, t in enumerate(tarihler(ilk)[:GUN_SAYISI]):
            html = ilk if i == 0 else getir(f"{KOK}{salon}?tarih={t[8:]}-{t[5:7]}-{t[:4]}")
            eserler += [link_ekle(e, KOK + salon) for e in ayristir(html, t)]
    return eserler
