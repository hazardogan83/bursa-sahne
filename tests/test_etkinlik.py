from datetime import date
from pathlib import Path

from bursa_sahne.kaynaklar import cocuga_uygun, tarih_araligi, yas_araligi
from bursa_sahne.kaynaklar import biletinial, nilufer, osmangazi

FX = Path(__file__).parent / "fixtures"


def oku(ad):
    return (FX / ad).read_text(encoding="utf-8")


def test_tarih_araligi():
    assert tarih_araligi("28 Kasım 2026") == ["2026-11-28"]
    assert tarih_araligi("09 - 11 Kasım 2026") == ["2026-11-09", "2026-11-10", "2026-11-11"]
    assert tarih_araligi("30 Kasım - 2 Aralık 2026") == ["2026-11-30", "2026-12-01", "2026-12-02"]
    assert tarih_araligi("31 Aralık - 1 Ocak 2027") == ["2026-12-31", "2027-01-01"]
    assert tarih_araligi("21.11.2026 Cumartesi 13:00") == ["2026-11-21"]
    assert tarih_araligi("16.11.2026 - 18.11.2026") == ["2026-11-16", "2026-11-17", "2026-11-18"]
    assert tarih_araligi("tarih yok") == []
    assert len(tarih_araligi("1 Ocak - 31 Aralık 2026")) == 62  # uzun aralık sınırlanır


def test_cocuga_uygun_ve_yas():
    assert cocuga_uygun("ANNE - ÇOCUK SANATSAL ETKİNLİKLER")
    assert cocuga_uygun("Minik eller için kukla atölyesi")
    assert not cocuga_uygun("Yaratıcı kodlama ve generatif sanat atölyesi")
    assert not cocuga_uygun("Ailenin sürüklendiği kaos")  # 'aile' tek başına yetmez
    assert not cocuga_uygun("Nilüfer Fikir Maratonu 18-26 yaş")  # yaş tek başına yetmez
    assert yas_araligi("5-8 yaş arası çocuklar için") == "5-8"
    assert yas_araligi("7 – 12 yaş") == "7-12"
    assert yas_araligi("herkes") == ""


def test_osmangazi():
    linkler = osmangazi.liste_linkleri(oku("osmangazi_liste.html"))
    assert "https://www.osmangazi.bel.tr/etkinlik/anne-cocuk-sanatsal-etkinlikler-2026-11-13-4" in linkler
    e = osmangazi.ayristir(oku("osmangazi_etkinlik.html"))
    assert e.tip == "etkinlik" and e.ad == "ANNE - ÇOCUK SANATSAL ETKİNLİKLER"
    assert e.turler == ["Atölye"]
    assert len(e.seanslar) == 22
    s = e.seanslar[0]
    assert (s.tarih, s.saat, s.mekan) == ("2026-11-09", "10:00", "EMEK YETENEK EVİ ve EĞİTİM MERKEZİ")


def test_nilufer():
    linkler = nilufer.liste_linkleri(oku("nilufer_liste.html"))
    assert "https://www.nilufer.bel.tr/etkinlik/cocuk-haklari-senligi" in linkler
    e = nilufer.ayristir(oku("nilufer_etkinlik.html"))
    assert e.ad == "Çocuk Hakları Şenliği" and e.turler == ["Şenlik"]
    assert e.konu.startswith("Çocukların sesinin") and e.afis.endswith("5195.jpg")
    assert [(s.tarih, s.saat) for s in e.seanslar] == [("2026-11-21", "13:00")]
    assert e.seanslar[0].mekan == "Nilüfer Belediyesi"
    assert nilufer.ayristir(oku("nilufer_etkinlik_yetiskin.html")) is None


def test_biletinial_etkinlik_linkleri():
    linkler = biletinial.liste_linkleri(oku("biletinial_etkinlik_liste.html"), "etkinlik")
    assert "/tr-tr/etkinlik/gingerbread-house-yapimi" in linkler
