"""YOLOX-lite dedektörü: ön işleme → çıkarım → sınıf eşleme → sınıf bazında NMS."""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np

from .cikarim import Oturum, oturum_ac
from .veri import COCO_ESLEME, KIMLIK_ESLEME, letterbox

MODEL_DIZINI = Path(__file__).resolve().parents[2] / "model"
# İnce ayarlı 2 sınıflı model (K-026); hazır COCO modeli karşılaştırma için repoda kalır
# Parça örtüşmesi (K-038): %5; test setinde ve VisDrone val'de %20'den kötü değil, 2×2'de iyi.
VARSAYILAN_ORTUSME = 0.05
VARSAYILAN_MODEL = MODEL_DIZINI / "yolox_tiny_lite_gemscout_640.onnx"  # v3 (K-036)
HAZIR_MODEL = MODEL_DIZINI / "yolox_tiny_lite_416x416_20220217.onnx"


def esleme_sec(model_yolu: str | Path) -> dict[int, int]:
    """İnce ayarlı gemscout modelleri (adında "gemscout") 2 sınıflıdır; diğerleri COCO."""
    return KIMLIK_ESLEME if "gemscout" in Path(model_yolu).stem else COCO_ESLEME


def parca_kutulari(sekil, parcalar: tuple[int, int], ortusme: float) -> list[tuple[int, ...]]:
    """Kareyi nx×ny örtüşen parçaya böler; (x0, y0, x1, y1) listesi, satır satır."""
    yuk, gen = sekil[:2]
    nx, ny = parcalar
    pg = int(round(gen / (nx - (nx - 1) * ortusme)))
    py = int(round(yuk / (ny - (ny - 1) * ortusme)))
    kutular = []
    for iy in range(ny):
        for ix in range(nx):
            x0 = round(ix * (gen - pg) / (nx - 1)) if nx > 1 else 0
            y0 = round(iy * (yuk - py) / (ny - 1)) if ny > 1 else 0
            kutular.append((x0, y0, min(x0 + pg, gen), min(y0 + py, yuk)))
    return kutular


def iou_matrisi(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """(n,4) ve (m,4) x1,y1,x2,y2 kutular için (n,m) IoU."""
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    x1 = np.maximum(a[:, None, 0], b[None, :, 0])
    y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2])
    y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    kesisim = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    alan_a = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])
    alan_b = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return kesisim / np.maximum(alan_a[:, None] + alan_b[None, :] - kesisim, 1e-9)


def nms(kutular: np.ndarray, skorlar: np.ndarray, esik: float) -> np.ndarray:
    """Açgözlü NMS; tutulan indeksleri skor sırasıyla döndürür (eşitlikte ilk gelen)."""
    sira = np.argsort(-skorlar, kind="stable")
    tut: list[int] = []
    while len(sira):
        i = int(sira[0])
        tut.append(i)
        if len(sira) == 1:
            break
        iou = iou_matrisi(kutular[i : i + 1], kutular[sira[1:]])[0]
        sira = sira[1:][iou <= esik]
    return np.array(tut, dtype=np.int64)


class Dedektor:
    """Tahmin çıktısı (n, 6): x1, y1, x2, y2 (özgün piksel), skor, gemscout sınıfı."""

    def __init__(
        self,
        model_yolu: str | Path = VARSAYILAN_MODEL,
        girdi_boyutu: int | None = None,
        nms_esigi: float = 0.65,
        oturum: Oturum | None = None,
        esleme: dict[int, int] | None = None,
        parcalar: tuple[int, int] = (1, 1),
        ortusme: float = VARSAYILAN_ORTUSME,
        donusumlu: bool = False,
    ):
        self.oturum = oturum or oturum_ac(str(model_yolu))
        self.esleme = esleme if esleme is not None else esleme_sec(model_yolu)
        self.parcalar = parcalar  # (yatay, dikey) parça sayısı; (1, 1) = tüm kare
        self.ortusme = ortusme
        # Verilmezse modelin giriş boyutu (416 ya da 640, K-035) ONNX'ten okunur.
        self.girdi_boyutu = girdi_boyutu or self._model_girdisi(self.oturum)
        self.nms_esigi = nms_esigi
        # Dönüşümlü tarama (canlı video): her karede tek parça taranır, öteki parçaların
        # son tespitleri yeniden kullanılır; model yükü parça sayısına bölünür (K-037).
        self.donusumlu = donusumlu
        self._sira = 0
        self._onbellek: dict[int, np.ndarray] = {}

    @staticmethod
    def _model_girdisi(oturum, varsayilan: int = 416) -> int:
        try:
            boyut = oturum.oturum.get_inputs()[0].shape[-1]
        except AttributeError:  # testlerdeki sahte oturumlar
            return varsayilan
        return boyut if isinstance(boyut, int) else varsayilan

    def tespit_et(self, goruntu: np.ndarray) -> tuple[np.ndarray, float]:
        """Tahminleri ve yalnız model çağrılarının toplam süresini (ms) döndürür.

        parcalar (1, 1) değilse kare örtüşen parçalara bölünür, her parça ayrı taranır ve
        sonuçlar sınıf bazında NMS ile birleştirilir (küçük nesneler için, K-027).
        """
        if self.parcalar == (1, 1):
            return self._tek(goruntu)
        kutular = parca_kutulari(goruntu.shape, self.parcalar, self.ortusme)
        if self.donusumlu:
            secili = [self._sira % len(kutular)]
            self._sira += 1
        else:
            secili = range(len(kutular))
        toplam = 0.0
        for k in secili:
            x0, y0, x1, y1 = kutular[k]
            t, ms = self._tek(goruntu[y0:y1, x0:x1])
            t[:, [0, 2]] += x0
            t[:, [1, 3]] += y0
            self._onbellek[k] = t
            toplam += ms
        sonuclar = [self._onbellek.get(k, np.zeros((0, 6))) for k in range(len(kutular))]
        return self._birlestir(np.concatenate(sonuclar)), toplam

    def _tek(self, goruntu: np.ndarray) -> tuple[np.ndarray, float]:
        tensor, oran = letterbox(goruntu, self.girdi_boyutu)
        t0 = time.perf_counter()
        dets, etiketler = self.oturum.calistir(tensor)[:2]
        sure_ms = (time.perf_counter() - t0) * 1000.0
        return self.son_isle(np.asarray(dets), np.asarray(etiketler), oran, goruntu.shape), sure_ms

    @staticmethod
    def _birlestir(t: np.ndarray, esik: float = 0.5) -> np.ndarray:
        """Parça sınırlarında iki kez gelen kutuları sınıf bazında NMS ile tekler."""
        if len(t) == 0:
            return np.zeros((0, 6))
        cikti = []
        for c in np.unique(t[:, 5]):
            k = t[t[:, 5] == c]
            cikti.append(k[nms(k[:, :4], k[:, 4], esik)])
        sonuc = np.concatenate(cikti)
        return sonuc[np.argsort(-sonuc[:, 4], kind="stable")]

    def son_isle(self, dets, etiketler, oran, sekil) -> np.ndarray:
        dets = dets.reshape(-1, 5).astype(np.float64)
        etiketler = etiketler.reshape(-1).astype(np.int64)
        secili = np.array([int(e) in self.esleme for e in etiketler], bool)
        dets, etiketler = dets[secili], etiketler[secili]
        if len(dets) == 0:
            return np.zeros((0, 6))
        siniflar = np.array([self.esleme[int(e)] for e in etiketler], np.float64)
        kutular = dets[:, :4] / oran
        kutular[:, [0, 2]] = kutular[:, [0, 2]].clip(0, sekil[1])
        kutular[:, [1, 3]] = kutular[:, [1, 3]].clip(0, sekil[0])
        cikti = []
        # COCO eşlemesi sonrası aynı nesne car+truck gibi iki kez gelebilir: sınıf bazında NMS.
        for c in np.unique(siniflar):
            m = siniflar == c
            k, s = kutular[m], dets[m, 4]
            tut = nms(k, s, self.nms_esigi)
            cikti.append(np.column_stack([k[tut], s[tut], np.full(len(tut), c)]))
        sonuc = np.concatenate(cikti)
        return sonuc[np.argsort(-sonuc[:, 4], kind="stable")]
