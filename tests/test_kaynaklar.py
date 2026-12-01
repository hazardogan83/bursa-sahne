import re
from pathlib import Path

from bursa_sahne.kaynaklar import biletinial, paribu

FX = Path(__file__).parent / "fixtures"


def oku(ad):
    return (FX / ad).read_text(encoding="utf-8")


def test_biletinial_liste_linkleri():
    filmler = biletinial.liste_linkleri(oku("biletinial_sinema_liste.html"), "sinema")
    assert "/tr-tr/sinema/zor-baba-4" in filmler and len(filmler) >= 20
    oyunlar = biletinial.liste_linkleri(oku("biletinial_tiyatro_liste.html"), "tiyatro")
    assert "/tr-tr/tiyatro/bir-adam-yaratmak-bursa-bb" in oyunlar


def test_biletinial_film_ayristir():
    e, event_id = biletinial.detay_ayristir(oku("biletinial_film.html"), "sinema")
    assert e.ad == "Zor Baba 4" and event_id == "75545"
    assert e.turler == ["Aile", "Komedi"] and e.sure_dk == 105 and e.yas == "10+"
    assert e.konu.startswith("Serinin dördüncü halkası") and "bileti" not in e.konu
    assert "John Hamburg" in e.kisiler and "Ben Stiller" in e.kisiler
    assert e.afis.startswith("https://")
    assert e.fragman == "_MCp6tDijIs"


def test_biletinial_tarihler_ve_seanslar():
    assert biletinial.tarihler(oku("biletinial_tarihler.html"))[:2] == ["2026-11-30", "2026-12-01"]
    seanslar = biletinial.seanslar_ayristir(oku("biletinial_seanslar.html"), "2026-12-01")
    assert [s.saat for s in seanslar] == ["12:00", "14:15", "16:30", "18:45", "21:00"]
    assert seanslar[0].mekan == "Cinetime ÖzdilekPark Bursa Nilüfer"
    assert seanslar[0].tarih == "2026-12-01"


def test_biletinial_oyun_ayristir():
    e, _ = biletinial.detay_ayristir(oku("biletinial_oyun.html"), "tiyatro")
    assert e.tip == "tiyatro" and e.ad == "Bir Adam Yaratmak"
    assert e.turler == ["Dram"] and e.sure_dk == 120 and e.yas == "12+"
    assert "Necip Fazıl Kısakürek" in e.kisiler
    assert len(e.seanslar) >= 3
    s = e.seanslar[0]
    assert (s.tarih, s.saat, s.mekan) == ("2026-12-03", "20:00", "Bursa Tayyare Kültür Merkezi")


def test_paribu_ayristir():
    eserler = paribu.ayristir(oku("paribu_salon.html"), "2026-11-30")
    assert len(eserler) >= 3
    aclik = next(e for e in eserler if e.ad.startswith("Açlık Oyunları"))
    assert aclik.turler == ["Macera"] and aclik.sure_dk == 158 and aclik.yas == "13+"
    assert aclik.afis.startswith("https://")
    for e in eserler:
        for s in e.seanslar:
            assert re.fullmatch(r"\d\d:\d\d", s.saat)
            assert s.mekan == "Paribu Cineverse Bursa Podyumpark" and s.tarih == "2026-11-30"
    assert paribu.tarihler(oku("paribu_salon.html"))[0] == "2026-11-30"


def test_biletinial_yakinda_linkleri():
    filmler = biletinial.yakinda_linkleri(oku("biletinial_yakinda.html"), "2026-12-01", "2027-01-31")
    assert ("/tr-tr/sinema/avengers-doomsday", "2026-12-18") in filmler
    assert all("2026-12-01" < t <= "2027-01-31" for _, t in filmler) and len(set(filmler)) == len(filmler)
