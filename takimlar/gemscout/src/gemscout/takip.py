"""Çoklu nesne takibi: ByteTrack benzeri, yalnız NumPy (faz-3/02).

Her iz sabit hızlı Kalman filtresiyle (cx, cy, a = w/h, h ve hızları) öngörülür. Eşleme
iki aşamalıdır (ByteTrack): önce yüksek skorlu tespitler, sonra eşleşmeyen izler düşük skorlu
tespitlerle eşlenir — kısmen örtülen ya da küçük nesnelerin izi kopmaz. Eşleme sınıf bazında,
IoU'ya göre açgözlüdür (en yüksek IoU önce). Ek bağımlılık yoktur.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .tespit import iou_matrisi

# Kalman gürültüsü yüksekliğe orantılı (ByteTrack/DeepSORT değerleri)
_KONUM_STD = 1.0 / 20
_HIZ_STD = 1.0 / 160


def _xyah(k: np.ndarray) -> np.ndarray:
    """(n, 4) x1, y1, x2, y2 → cx, cy, w/h, h."""
    w, h = k[:, 2] - k[:, 0], k[:, 3] - k[:, 1]
    return np.stack([k[:, 0] + w / 2, k[:, 1] + h / 2, w / np.maximum(h, 1e-6), h], axis=1)


def _xyxy(d: np.ndarray) -> np.ndarray:
    """(n, 8) durum → (n, 4) x1, y1, x2, y2."""
    cx, cy, h = d[:, 0], d[:, 1], d[:, 3]
    w = d[:, 2] * h
    return np.stack([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], axis=1)


class Kalman:
    """Sabit hız modeli; durum x = [cx, cy, a, h, vcx, vcy, va, vh].

    Gürültüler köşegen olduğundan dört boyut birbirinden bağımsızdır: 8×8 kovaryans yerine
    boyut başına (konum, konum-hız, hız) varyansları tutulur: P (3, 4). Tüm izler tek
    seferde, matris çarpımı olmadan hesaplanır (K-042); sonuç 8×8 biçimle aynıdır.
    """

    def __init__(self, olcum: np.ndarray):
        h = olcum[3]
        self.x = np.r_[olcum, np.zeros(4)]
        konum = [2 * _KONUM_STD * h, 2 * _KONUM_STD * h, 1e-2, 2 * _KONUM_STD * h]
        hiz = [10 * _HIZ_STD * h, 10 * _HIZ_STD * h, 1e-5, 10 * _HIZ_STD * h]
        self.P = np.stack([np.square(konum), np.zeros(4), np.square(hiz)])

    @staticmethod
    def _std(h: np.ndarray, katsayi: float, oran_std: float) -> np.ndarray:
        s = np.repeat((katsayi * h)[:, None], 4, axis=1)
        s[:, 2] = oran_std
        return s

    @classmethod
    def _yaz(cls, filtreler: list[Kalman], x: np.ndarray, P: np.ndarray) -> None:
        for f, xi, Pi in zip(filtreler, x, P, strict=True):
            f.x, f.P = xi, Pi

    @classmethod
    def ongor(cls, filtreler: list[Kalman]) -> None:
        if not filtreler:
            return
        x = np.stack([f.x for f in filtreler])
        P = np.stack([f.P for f in filtreler])
        h = x[:, 3].copy()
        x[:, :4] += x[:, 4:]
        P[:, 0] += 2 * P[:, 1] + P[:, 2] + np.square(cls._std(h, _KONUM_STD, 1e-2))
        P[:, 1] += P[:, 2]
        P[:, 2] += np.square(cls._std(h, _HIZ_STD, 1e-5))
        cls._yaz(filtreler, x, P)

    @classmethod
    def guncelle(cls, filtreler: list[Kalman], olcumler: np.ndarray) -> None:
        if not filtreler:
            return
        x = np.stack([f.x for f in filtreler])
        P = np.stack([f.P for f in filtreler])
        S = P[:, 0] + np.square(cls._std(x[:, 3], _KONUM_STD, 1e-1))
        k_konum, k_hiz = P[:, 0] / S, P[:, 1] / S
        fark = olcumler - x[:, :4]
        x[:, :4] += k_konum * fark
        x[:, 4:] += k_hiz * fark
        P[:, 2] -= k_hiz * P[:, 1]
        P[:, 1] *= 1 - k_konum
        P[:, 0] *= 1 - k_konum
        cls._yaz(filtreler, x, P)


@dataclass
class Iz:
    no: int
    sinif: int
    skor: float
    kalman: Kalman
    isabet: int = 1
    kayip: int = 0  # son güncellemeden beri geçen kare
    onayli: bool = False

    @property
    def kutu(self) -> np.ndarray:
        return _xyxy(self.kalman.x[None])[0]


def _kutular(izler: list[Iz]) -> np.ndarray:
    return _xyxy(np.stack([iz.kalman.x for iz in izler]))


def _acgozlu_esle(iou: np.ndarray, esik: float) -> list[tuple[int, int]]:
    """En yüksek IoU'dan başlayarak birebir eşler; esik altını eşlemez."""
    if iou.size == 0:
        return []
    ciftler, kullanilan_i, kullanilan_j = [], set(), set()
    ii, jj = np.nonzero(iou >= esik)
    sira = np.argsort(-iou[ii, jj], kind="stable")
    for i, j in zip(ii[sira].tolist(), jj[sira].tolist(), strict=True):
        if i in kullanilan_i or j in kullanilan_j:
            continue
        ciftler.append((i, j))
        kullanilan_i.add(i)
        kullanilan_j.add(j)
    return ciftler


class Takipci:
    """guncelle(tespitler) → (m, 7): x1, y1, x2, y2, skor, sınıf, iz_no.

    Yalnız bu karede bir tespitle güncellenen onaylı izler döner.
    """

    def __init__(
        self,
        yuksek_esik: float = 0.5,
        dusuk_esik: float = 0.1,
        yeni_iz_esigi: float = 0.6,
        esleme_iou: float = 0.2,
        dusuk_esleme_iou: float = 0.5,
        onay_isabeti: int = 2,
        en_cok_kayip: int = 30,
    ):
        self.yuksek_esik = yuksek_esik
        self.dusuk_esik = dusuk_esik
        self.yeni_iz_esigi = yeni_iz_esigi
        self.esleme_iou = esleme_iou
        self.dusuk_esleme_iou = dusuk_esleme_iou
        self.onay_isabeti = onay_isabeti
        self.en_cok_kayip = en_cok_kayip
        self.izler: list[Iz] = []
        self._sonraki_no = 1
        self.kare = 0

    def _esle(self, izler: list[Iz], tespitler: np.ndarray, esik: float):
        if not izler or len(tespitler) == 0:
            return [], list(range(len(izler))), list(range(len(tespitler)))
        iou = iou_matrisi(_kutular(izler), tespitler[:, :4])
        ciftler = _acgozlu_esle(iou, esik)
        eslenen_i = {i for i, _ in ciftler}
        eslenen_j = {j for _, j in ciftler}
        return (ciftler, [i for i in range(len(izler)) if i not in eslenen_i],
                [j for j in range(len(tespitler)) if j not in eslenen_j])

    def _uygula(self, izler: list[Iz], tespitler: np.ndarray, ciftler) -> list[Iz]:
        if not ciftler:
            return []
        eslenen = [izler[i] for i, _ in ciftler]
        t = tespitler[[j for _, j in ciftler]]
        Kalman.guncelle([iz.kalman for iz in eslenen], _xyah(t))
        for iz, skor in zip(eslenen, t[:, 4].tolist(), strict=True):
            iz.skor = skor
            iz.isabet += 1
            iz.kayip = 0
            if iz.isabet >= self.onay_isabeti:
                iz.onayli = True
        return eslenen

    def guncelle(self, tespitler: np.ndarray) -> np.ndarray:
        self.kare += 1
        tespitler = np.asarray(tespitler, dtype=np.float64).reshape(-1, 6)
        Kalman.ongor([iz.kalman for iz in self.izler])
        for iz in self.izler:
            iz.kayip += 1
        guncellenen: list[Iz] = []
        for c in np.unique(np.r_[tespitler[:, 5], [iz.sinif for iz in self.izler]]):
            t = tespitler[tespitler[:, 5] == c]
            yuksek = t[t[:, 4] >= self.yuksek_esik]
            dusuk = t[(t[:, 4] >= self.dusuk_esik) & (t[:, 4] < self.yuksek_esik)]
            izler = [iz for iz in self.izler if iz.sinif == c]
            onayli = [iz for iz in izler if iz.onayli]
            aday = [iz for iz in izler if not iz.onayli]

            # 1) onaylı izler ↔ yüksek skorlu tespitler
            ciftler, kalan_i, kalan_y = self._esle(onayli, yuksek, self.esleme_iou)
            guncellenen += self._uygula(onayli, yuksek, ciftler)
            # 2) eşleşmeyen onaylı izler ↔ düşük skorlu tespitler (ByteTrack)
            kalan_izler = [onayli[i] for i in kalan_i]
            ciftler, _, _ = self._esle(kalan_izler, dusuk, self.dusuk_esleme_iou)
            guncellenen += self._uygula(kalan_izler, dusuk, ciftler)
            # 3) aday (henüz onaysız) izler ↔ kalan yüksek skorlu tespitler
            kalan_yuksek = yuksek[kalan_y]
            ciftler, _, kalan_y2 = self._esle(aday, kalan_yuksek, self.esleme_iou)
            guncellenen += self._uygula(aday, kalan_yuksek, ciftler)
            # 4) eşleşmeyen güçlü tespitlerden yeni iz
            for t_ in kalan_yuksek[kalan_y2]:
                if t_[4] < self.yeni_iz_esigi:
                    continue
                iz = Iz(no=self._sonraki_no, sinif=int(c), skor=float(t_[4]),
                        kalman=Kalman(_xyah(t_[None, :4])[0]), onayli=self.kare == 1)
                self._sonraki_no += 1
                self.izler.append(iz)
                guncellenen.append(iz)

        # Aday iz bir kare bile kaçırırsa silinir; onaylı iz en_cok_kayip kare tutulur.
        self.izler = [iz for iz in self.izler
                      if iz.kayip == 0 or (iz.onayli and iz.kayip <= self.en_cok_kayip)]
        onayli = [iz for iz in guncellenen if iz.onayli]
        if not onayli:
            return np.zeros((0, 7))
        return np.column_stack([_kutular(onayli), [(iz.skor, iz.sinif, iz.no) for iz in onayli]])
