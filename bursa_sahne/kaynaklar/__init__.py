import re
import time
from datetime import date, datetime, timedelta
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


AYLAR = {"ocak": 1, "şubat": 2, "mart": 3, "nisan": 4, "mayıs": 5, "haziran": 6, "temmuz": 7,
         "ağustos": 8, "eylül": 9, "ekim": 10, "kasım": 11, "aralık": 12}
EN_UZUN_ARALIK = 62  # gün; yıllık "her gün" etkinlikleri listeyi boğmasın
COCUK_RE = re.compile(r"çocuk|masal|kukla|minik|okul öncesi|ilkokul|anaokul|aile boyu|ailece")


def _kucuk(metin: str) -> str:
    return metin.replace("İ", "i").replace("I", "ı").lower()


def tarih_araligi(metin: str) -> list[str]:
    """'09 - 30 Kasım 2026', '30 Kasım - 2 Aralık 2026', '21.11.2026' → ISO gün listesi."""
    m = _kucuk(metin)
    sayisal = [date(int(y), int(a), int(g)) for g, a, y in re.findall(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", m)]
    if sayisal:
        bas, bit = sayisal[0], sayisal[-1]
    else:
        ay = "|".join(AYLAR)
        r = re.search(rf"(\d{{1,2}})\s*(?:({ay})\s*)?[-–]\s*(\d{{1,2}})\s+({ay})\s+(\d{{4}})", m)
        if r:
            g1, a1, g2, a2, y = r.groups()
            bit = date(int(y), AYLAR[a2], int(g2))
            a1 = AYLAR[a1] if a1 else bit.month
            bas = date(int(y) - (a1 > bit.month), a1, int(g1))
        else:
            r = re.search(rf"(\d{{1,2}})\s+({ay})\s+(\d{{4}})", m)
            if not r:
                return []
            bas = bit = date(int(r.group(3)), AYLAR[r.group(2)], int(r.group(1)))
    gun_sayisi = min((bit - bas).days + 1, EN_UZUN_ARALIK)
    return [(bas + timedelta(days=i)).isoformat() for i in range(max(gun_sayisi, 1))]


def cocuga_uygun(metin: str) -> bool:
    """Başlık/kategori için: açıklamada geçen "çocuklar ücretsiz" gibi ifadeler yanıltır."""
    return bool(COCUK_RE.search(_kucuk(metin)))


def yas_araligi(metin: str) -> str:
    r = re.search(r"(\d+)\s*[-–]\s*(\d+)\s*yaş", _kucuk(metin))
    return f"{r.group(1)}-{r.group(2)}" if r else ""


def link_ekle(e, url: str):
    for s in e.seanslar:
        s.link = url
    return e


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
