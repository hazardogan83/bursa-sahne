from dataclasses import dataclass, field


@dataclass
class Seans:
    tarih: str   # "YYYY-MM-DD"
    saat: str    # "HH:MM"
    mekan: str
    link: str = ""  # bilet/ayrıntı sayfası


@dataclass
class Eser:
    tip: str                 # "sinema" | "tiyatro" | "etkinlik"
    ad: str
    turler: list[str] = field(default_factory=list)
    sure_dk: int | None = None
    yas: str = ""
    konu: str = ""
    kisiler: str = ""
    afis: str = ""
    fragman: str = ""        # YouTube video kimliği
    vizyon: str = ""         # "YYYY-MM-DD", henüz gösterimde olmayan filmler
    link: str = ""           # seansı olmayanlar için bilet/ayrıntı sayfası
    cocuk: bool = False
    seanslar: list[Seans] = field(default_factory=list)
