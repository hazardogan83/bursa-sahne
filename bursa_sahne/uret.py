import json
import re
import unicodedata
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from bursa_sahne.model import Eser

TZ = ZoneInfo("Europe/Istanbul")
ROMA = {"ii": "2", "iii": "3", "iv": "4", "v": "5"}


def bugun() -> date:
    return datetime.now(TZ).date()


def anahtar(ad: str) -> str:
    s = ad.replace("İ", "i").replace("I", "ı").lower()
    s = unicodedata.normalize("NFKD", s.replace("ı", "i"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    kelimeler = re.sub(r"[^\w\s]", " ", s).split()
    return " ".join(ROMA.get(k, k) for k in kelimeler)


def birlestir(eserler: list[Eser]) -> list[Eser]:
    sonuc: dict[tuple, Eser] = {}
    for e in eserler:
        k = (e.tip, anahtar(e.ad))
        if k not in sonuc:
            sonuc[k] = Eser(**{**asdict(e), "seanslar": list(e.seanslar)})
            continue
        hedef = sonuc[k]
        for alan in ("turler", "sure_dk", "yas", "konu", "kisiler", "afis", "fragman", "vizyon", "link", "cocuk"):
            if not getattr(hedef, alan):
                setattr(hedef, alan, getattr(e, alan))
        hedef.seanslar += [s for s in e.seanslar if s not in hedef.seanslar]
    for e in sonuc.values():
        e.seanslar.sort(key=lambda s: (s.tarih, s.saat, s.mekan))
    return sorted(sonuc.values(), key=lambda e: anahtar(e.ad))


def cocuk_mu(e: Eser) -> bool:
    if e.tip == "etkinlik":
        return True  # etkinlik kaynakları yalnız çocuğa uygun olanları döndürür
    if e.tip == "sinema":
        return bool({"Animasyon", "Aile"} & set(e.turler))
    return any("Çocuk" in t for t in e.turler) or bool(re.fullmatch(r"\d+-\d+", e.yas))


def topla(kaynaklar: dict, gun: date) -> dict:
    tum, alinamayan = [], []
    for ad, cek in kaynaklar.items():
        try:
            tum += cek()
        except Exception as hata:  # bir kaynak bozulsa da diğerleri yayınlanır
            print(f"[{ad}] alınamadı: {hata!r}")
            alinamayan.append(ad)
    gun_s = gun.isoformat()
    for e in tum:
        e.seanslar = [s for s in e.seanslar if s.tarih >= gun_s]
    eserler = [e for e in birlestir(tum) if e.seanslar or e.vizyon >= gun_s]
    for e in eserler:
        e.cocuk = e.cocuk or cocuk_mu(e)
    return {
        "guncelleme": datetime.now(TZ).isoformat(timespec="minutes"),
        "alinamayan": alinamayan,
        "eserler": [asdict(e) for e in eserler],
    }


def main():
    from bursa_sahne.kaynaklar import biletinial, nilufer, osmangazi, paribu

    kaynaklar = {
        "Biletinial sinema": biletinial.cek_sinema,
        "Paribu Cineverse": paribu.cek,
        "Biletinial yakında": biletinial.cek_yakinda,
        "Biletinial tiyatro": biletinial.cek_tiyatro,
        "Biletinial etkinlik": biletinial.cek_etkinlik,
        "Osmangazi Belediyesi": osmangazi.cek,
        "Nilüfer Belediyesi": nilufer.cek,
    }
    veri = topla(kaynaklar, bugun())
    yol = Path(__file__).resolve().parent.parent / "site" / "veri.json"
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(veri['eserler'])} eser, alınamayan: {veri['alinamayan']}")


if __name__ == "__main__":
    main()
