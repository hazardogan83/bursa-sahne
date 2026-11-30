import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
GUN_SAYISI = 7
_oturum = requests.Session()
_oturum.headers["User-Agent"] = UA


def getir(url: str, xhr: bool = False) -> str:
    time.sleep(0.3)  # sitelere nazik davran
    r = _oturum.get(url, timeout=30, headers={"X-Requested-With": "XMLHttpRequest"} if xhr else None)
    r.raise_for_status()
    return r.text


def gun_araligi() -> tuple[str, str]:
    bugun = datetime.now(ZoneInfo("Europe/Istanbul")).date()
    return bugun.isoformat(), (bugun + timedelta(days=GUN_SAYISI - 1)).isoformat()


def her_birini_dene(ogeler, islem) -> list:
    """Tek bir film/oyun bozuksa atla; hepsi bozuksa kaynağı hatalı say."""
    sonuc, hatalar = [], 0
    for o in ogeler:
        try:
            sonuc.append(islem(o))
        except Exception as hata:
            hatalar += 1
            print(f"  atlandı {o}: {hata!r}")
    if ogeler and hatalar == len(ogeler):
        raise RuntimeError("hiçbir öğe okunamadı")
    return sonuc
