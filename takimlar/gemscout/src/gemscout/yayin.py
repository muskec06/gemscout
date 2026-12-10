"""Tespit/iz sonuçlarını İHA/İKA'ya ya da yer istasyonuna UDP-JSON ile iletir (faz-3/04).

Her kare bir datagram: {"kare", "zaman", "genislik", "yukseklik", "saglayici",
"izler": [{"no", "sinif", "kutu": [x1, y1, x2, y2], "skor"}]}. Kutular piksel cinsindendir.
Bağımlılık yoktur; MAVLink köprüsü (ör. yer istasyonunda) bu akışı okuyabilir (K-034).
"""

from __future__ import annotations

import json
import socket

import numpy as np

from .cizim import SINIF_ADLARI

EN_COK_IZ = 300  # 64 KB UDP sınırının altında kalmak için (~80 bayt/iz)


def mesaj(kare_no: int, zaman: float, izler: np.ndarray, sekil: tuple, saglayici: str) -> bytes:
    liste = [
        {"no": int(r[6]), "sinif": SINIF_ADLARI.get(int(r[5]), str(int(r[5]))),
         "kutu": [round(float(v), 1) for v in r[:4]], "skor": round(float(r[4]), 3)}
        for r in izler[:EN_COK_IZ]
    ]
    d = {"kare": kare_no, "zaman": round(zaman, 4), "genislik": int(sekil[1]),
         "yukseklik": int(sekil[0]), "saglayici": saglayici, "izler": liste}
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()


class UdpYayin:
    def __init__(self, hedef: str):
        adres, port = hedef.rsplit(":", 1)
        self.hedef = (adres, int(port))
        self.soket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def gonder(self, veri: bytes) -> None:
        try:
            self.soket.sendto(veri, self.hedef)
        except OSError:
            pass  # alıcı yoksa çıkarım durmaz

    def kapat(self) -> None:
        self.soket.close()
