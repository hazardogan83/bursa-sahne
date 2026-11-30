"""Osmangazi Belediyesi etkinlikleri: yalnız çocuğa uygun olanlar."""
import re

from bs4 import BeautifulSoup

from bursa_sahne.kaynaklar import cocuga_uygun, getir, her_birini_dene, link_ekle, tarih_araligi, yas_araligi
from bursa_sahne.model import Eser, Seans

KOK = "https://www.osmangazi.bel.tr"


def liste_linkleri(html: str) -> list[str]:
    return sorted(set(re.findall(rf'href="({KOK}/etkinlik/[^"#?]+)"', html)))


def ayristir(html: str) -> Eser | None:
    soup = BeautifulSoup(html, "html.parser")
    bilgi = {s.get_text(strip=True): s.find_next_sibling("p").get_text(" ", strip=True)
             for s in soup.select(".specs-item strong") if s.find_next_sibling("p")}
    baslik = soup.find("title").get_text(strip=True).split("|")[0].strip()
    etiket = soup.select_one("h5.thumb-info-title a.thumb-info-inner")
    kategori = etiket.get_text(strip=True) if etiket else ""
    tum_metin = soup.get_text(" ", strip=True)
    if not cocuga_uygun(f"{baslik} {kategori}"):
        return None
    saat = re.search(r"\d\d:\d\d", bilgi.get("Saat", ""))
    mekan = bilgi.get("Yer") or "Osmangazi Belediyesi"
    afis = soup.select_one("img.img-fluid[src*='/storage/']")
    return Eser(
        tip="etkinlik",
        ad=baslik,
        turler=[kategori[0] + kategori[1:].replace("I", "ı").replace("İ", "i").lower()] if kategori else ["Etkinlik"],
        yas=yas_araligi(tum_metin),
        afis=KOK + afis["src"] if afis and afis["src"].startswith("/") else "",
        seanslar=[Seans(g, saat.group() if saat else "", mekan) for g in tarih_araligi(bilgi.get("Tarih", ""))],
    )


def _cek(link: str) -> Eser | None:
    e = ayristir(getir(link))
    return link_ekle(e, link) if e else None


def cek() -> list[Eser]:
    linkler = liste_linkleri(getir(f"{KOK}/etkinlikler"))
    return [e for e in her_birini_dene(linkler, _cek) if e]
