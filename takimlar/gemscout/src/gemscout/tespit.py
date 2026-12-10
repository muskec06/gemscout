"""YOLOX-lite dedektörü: ön işleme → çıkarım → sınıf eşleme → sınıf bazında NMS."""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np

from .cikarim import Oturum, oturum_ac
from .veri import COCO_ESLEME, KIMLIK_ESLEME, letterbox

MODEL_DIZINI = Path(__file__).resolve().parents[2] / "model"
# İnce ayarlı 2 sınıflı model (K-026); hazır COCO modeli karşılaştırma için repoda kalır
VARSAYILAN_MODEL = MODEL_DIZINI / "yolox_tiny_lite_gemscout.onnx"
HAZIR_MODEL = MODEL_DIZINI / "yolox_tiny_lite_416x416_20220217.onnx"


def esleme_sec(model_yolu: str | Path) -> dict[int, int]:
    """İnce ayarlı gemscout modelleri (adında "gemscout") 2 sınıflıdır; diğerleri COCO."""
    return KIMLIK_ESLEME if "gemscout" in Path(model_yolu).stem else COCO_ESLEME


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
        girdi_boyutu: int = 416,
        nms_esigi: float = 0.65,
        oturum: Oturum | None = None,
        esleme: dict[int, int] | None = None,
    ):
        self.oturum = oturum or oturum_ac(str(model_yolu))
        self.esleme = esleme if esleme is not None else esleme_sec(model_yolu)
        self.girdi_boyutu = girdi_boyutu
        self.nms_esigi = nms_esigi

    def tespit_et(self, goruntu: np.ndarray) -> tuple[np.ndarray, float]:
        """Tahminleri ve yalnız çıkarımın süresini (ms) döndürür."""
        tensor, oran = letterbox(goruntu, self.girdi_boyutu)
        t0 = time.perf_counter()
        dets, etiketler = self.oturum.calistir(tensor)[:2]
        sure_ms = (time.perf_counter() - t0) * 1000.0
        return self.son_isle(np.asarray(dets), np.asarray(etiketler), oran, goruntu.shape), sure_ms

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
