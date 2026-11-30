"""Nilüfer Belediyesi etkinlikleri: yalnız çocuğa uygun olanlar."""
import re

from bs4 import BeautifulSoup

from bursa_sahne.kaynaklar import cocuga_uygun, getir, her_birini_dene, link_ekle, tarih_araligi, yas_araligi
from bursa_sahne.model import Eser, Seans

KOK = "https://www.nilufer.bel.tr"


def liste_linkleri(html: str) -> list[str]:
    return sorted(set(re.findall(rf'href="({KOK}/etkinlik/[^"#?]+)"', html)))


def ayristir(html: str) -> Eser | None:
    soup = BeautifulSoup(html, "html.parser")
    bilgi = {s.get_text(strip=True).rstrip(":"): s.find_next_sibling("span").get_text(" ", strip=True)
             for s in soup.select(".info-area span.title") if s.find_next_sibling("span")}
    ozet = soup.select_one(".overview")
    baslik = ozet.h3.get_text(strip=True) if ozet and ozet.h3 else soup.find("title").get_text(strip=True)
    if ozet and ozet.h3:
        ozet.h3.decompose()
    konu = ozet.get_text(" ", strip=True) if ozet else ""
    if not cocuga_uygun(f"{baslik} {bilgi.get('Kategori', '')}"):
        return None
    tarih = bilgi.get("Tarih", "")
    saat = re.search(r"\d\d:\d\d", tarih)
    mekan = bilgi.get("Yer") or bilgi.get("Adres") or "Nilüfer Belediyesi"
    afis = soup.select_one("img[src*='/i/etkinlik/']")
    return Eser(
        tip="etkinlik",
        ad=baslik,
        turler=[bilgi["Kategori"]] if bilgi.get("Kategori") else ["Etkinlik"],
        yas=yas_araligi(konu),
        konu=konu,
        afis=afis["src"] if afis else "",
        seanslar=[Seans(g, saat.group() if saat else "", mekan) for g in tarih_araligi(tarih)],
    )


def _cek(link: str) -> Eser | None:
    e = ayristir(getir(link))
    return link_ekle(e, link) if e else None


def cek() -> list[Eser]:
    linkler = liste_linkleri(getir(f"{KOK}/etkinlikler"))
    return [e for e in her_birini_dene(linkler, _cek) if e]
