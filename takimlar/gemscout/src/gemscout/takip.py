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
    w, h = k[2] - k[0], k[3] - k[1]
    return np.array([k[0] + w / 2, k[1] + h / 2, w / max(h, 1e-6), h], dtype=np.float64)


def _xyxy(d: np.ndarray) -> np.ndarray:
    cx, cy, a, h = d[:4]
    w = a * h
    return np.array([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2])


class Kalman:
    """8 durumlu sabit hız modeli: [cx, cy, a, h, vcx, vcy, va, vh]."""

    F = np.eye(8)
    F[:4, 4:] = np.eye(4)
    H = np.eye(4, 8)

    def __init__(self, olcum: np.ndarray):
        h = olcum[3]
        self.x = np.r_[olcum, np.zeros(4)]
        std = [2 * _KONUM_STD * h, 2 * _KONUM_STD * h, 1e-2, 2 * _KONUM_STD * h,
               10 * _HIZ_STD * h, 10 * _HIZ_STD * h, 1e-5, 10 * _HIZ_STD * h]
        self.P = np.diag(np.square(std))

    def ongor(self) -> None:
        h = self.x[3]
        std = [_KONUM_STD * h, _KONUM_STD * h, 1e-2, _KONUM_STD * h,
               _HIZ_STD * h, _HIZ_STD * h, 1e-5, _HIZ_STD * h]
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + np.diag(np.square(std))

    def guncelle(self, olcum: np.ndarray) -> None:
        h = self.x[3]
        R = np.diag(np.square([_KONUM_STD * h, _KONUM_STD * h, 1e-1, _KONUM_STD * h]))
        S = self.H @ self.P @ self.H.T + R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        self.x = self.x + K @ (olcum - self.H @ self.x)
        self.P = (np.eye(8) - K @ self.H) @ self.P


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
        return _xyxy(self.kalman.x)


def _acgozlu_esle(iou: np.ndarray, esik: float) -> list[tuple[int, int]]:
    """En yüksek IoU'dan başlayarak birebir eşler; esik altını eşlemez."""
    if iou.size == 0:
        return []
    ciftler, kullanilan_i, kullanilan_j = [], set(), set()
    for k in np.argsort(-iou, axis=None, kind="stable"):
        i, j = divmod(int(k), iou.shape[1])
        if iou[i, j] < esik:
            break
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
        iou = iou_matrisi(np.stack([iz.kutu for iz in izler]), tespitler[:, :4])
        ciftler = _acgozlu_esle(iou, esik)
        eslenen_i = {i for i, _ in ciftler}
        eslenen_j = {j for _, j in ciftler}
        return (ciftler, [i for i in range(len(izler)) if i not in eslenen_i],
                [j for j in range(len(tespitler)) if j not in eslenen_j])

    def _uygula(self, iz: Iz, t: np.ndarray) -> None:
        iz.kalman.guncelle(_xyah(t[:4]))
        iz.skor = float(t[4])
        iz.isabet += 1
        iz.kayip = 0
        if iz.isabet >= self.onay_isabeti:
            iz.onayli = True

    def guncelle(self, tespitler: np.ndarray) -> np.ndarray:
        self.kare += 1
        tespitler = np.asarray(tespitler, dtype=np.float64).reshape(-1, 6)
        for iz in self.izler:
            iz.kalman.ongor()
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
            for i, j in ciftler:
                self._uygula(onayli[i], yuksek[j])
                guncellenen.append(onayli[i])
            # 2) eşleşmeyen onaylı izler ↔ düşük skorlu tespitler (ByteTrack)
            kalan_izler = [onayli[i] for i in kalan_i]
            ciftler, _, _ = self._esle(kalan_izler, dusuk, self.dusuk_esleme_iou)
            for i, j in ciftler:
                self._uygula(kalan_izler[i], dusuk[j])
                guncellenen.append(kalan_izler[i])
            # 3) aday (henüz onaysız) izler ↔ kalan yüksek skorlu tespitler
            kalan_yuksek = yuksek[kalan_y]
            ciftler, _, kalan_y2 = self._esle(aday, kalan_yuksek, self.esleme_iou)
            for i, j in ciftler:
                self._uygula(aday[i], kalan_yuksek[j])
                guncellenen.append(aday[i])
            # 4) eşleşmeyen güçlü tespitlerden yeni iz
            for t_ in kalan_yuksek[kalan_y2]:
                if t_[4] < self.yeni_iz_esigi:
                    continue
                iz = Iz(no=self._sonraki_no, sinif=int(c), skor=float(t_[4]),
                        kalman=Kalman(_xyah(t_[:4])), onayli=self.kare == 1)
                self._sonraki_no += 1
                self.izler.append(iz)
                guncellenen.append(iz)

        # Aday iz bir kare bile kaçırırsa silinir; onaylı iz en_cok_kayip kare tutulur.
        self.izler = [iz for iz in self.izler
                      if iz.kayip == 0 or (iz.onayli and iz.kayip <= self.en_cok_kayip)]
        cikti = [np.r_[iz.kutu, iz.skor, iz.sinif, iz.no] for iz in guncellenen if iz.onayli]
        return np.array(cikti).reshape(-1, 7)
