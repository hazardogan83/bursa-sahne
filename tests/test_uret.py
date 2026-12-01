from datetime import date, datetime
from zoneinfo import ZoneInfo

from bursa_sahne.model import Eser, Seans
from bursa_sahne.uret import anahtar, birlestir, bugun, topla


def _film(ad, mekan, tarih="2026-12-01", **kw):
    return Eser(tip="sinema", ad=ad, seanslar=[Seans(tarih, "20:00", mekan)], **kw)


def test_ayni_film_birlesir():
    a = _film("GLADYATÖR III", "Cinemaximum Korupark")
    b = _film("Gladyatör 3", "Paribu Cineverse Kent", konu="Arena.")
    sonuc = birlestir([a, b])
    assert len(sonuc) == 1
    assert len(sonuc[0].seanslar) == 2
    assert sonuc[0].konu == "Arena."


def test_anahtar_turkce_ve_noktalama():
    assert anahtar("İÇERİDEKİ: Adam!") == anahtar("içerideki adam")


def test_tiyatro_ve_sinema_ayni_ad_birlesmez():
    t = Eser(tip="tiyatro", ad="Hamlet", seanslar=[Seans("2026-12-01", "20:30", "Tayyare")])
    assert len(birlestir([_film("Hamlet", "X"), t])) == 2


def test_hatali_kaynak_atlanir():
    veri = topla({"a": lambda: [_film("Film", "X")], "b": lambda: 1 / 0}, date(2026, 12, 1))
    assert veri["alinamayan"] == ["b"]
    assert len(veri["eserler"]) == 1


def test_gecmis_seans_atilir():
    e = _film("Film", "X", tarih="2026-11-30")
    e.seanslar.append(Seans("2026-12-01", "21:00", "X"))
    eski = _film("Eski", "X", tarih="2026-11-29")
    veri = topla({"a": lambda: [e, eski]}, date(2026, 12, 1))
    assert [x["ad"] for x in veri["eserler"]] == ["Film"]
    assert [s["tarih"] for s in veri["eserler"][0]["seanslar"]] == ["2026-12-01"]


def test_bugun_istanbul():
    assert bugun() == datetime.now(ZoneInfo("Europe/Istanbul")).date()


def test_cocuk_isareti():
    from bursa_sahne.uret import cocuk_mu
    assert cocuk_mu(Eser(tip="sinema", ad="Şapkalı Kedi", turler=["Macera", "Animasyon"]))
    assert cocuk_mu(Eser(tip="sinema", ad="Zor Baba 4", turler=["Aile", "Komedi"]))
    assert not cocuk_mu(Eser(tip="sinema", ad="Buddy", turler=["Korku"]))
    assert cocuk_mu(Eser(tip="tiyatro", ad="Brave Stars", turler=["Çocuk Oyunu"], yas="6-12"))
    assert not cocuk_mu(Eser(tip="tiyatro", ad="Baba", turler=["Dram"], yas="12+"))
    assert cocuk_mu(Eser(tip="etkinlik", ad="Masal Saati"))


def test_topla_cocuk_isaretler():
    film = _film("Şapkalı Kedi", "X", turler=["Animasyon"])
    veri = topla({"a": lambda: [film]}, date(2026, 12, 1))
    assert veri["eserler"][0]["cocuk"] is True


def test_topla_seanssiz_vizyon_filmini_tutar():
    yeni = Eser(tip="sinema", ad="Yeni Film", vizyon="2026-12-18")
    eski = Eser(tip="sinema", ad="Eski Film", vizyon="2026-11-01")
    veri = topla({"x": lambda: [yeni, eski]}, date(2026, 12, 1))
    assert [e["ad"] for e in veri["eserler"]] == ["Yeni Film"]
