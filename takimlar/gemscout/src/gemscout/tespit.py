"""YOLOX-lite dedektörü: ön işleme → çıkarım → sınıf eşleme → sınıf bazında NMS."""

from __future__ import annotations

import time
from dataclasses import dataclass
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
    kesisim = np.maximum(x2 - x1, 0) * np.maximum(y2 - y1, 0)
    alan_a = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])
    alan_b = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return kesisim / np.maximum(alan_a[:, None] + alan_b[None, :] - kesisim, 1e-9)


def _cakisan_ciftler(k: np.ndarray, esik: float) -> tuple[np.ndarray, np.ndarray]:
    """IoU > esik olan (i, j), i < j çiftleri; i'ye göre sıralı.

    Yalnız x ekseninde örtüşen çiftlerin IoU'su hesaplanır (iou_matrisi ile aynı formül);
    kalabalık karede tüm çiftlerin küçük bir bölümüdür.
    """
    n = len(k)
    xs = np.argsort(k[:, 0], kind="stable")
    x1 = k[xs, 0]
    # xs sırasında p'den sonra gelip x1'i p'nin x2'sinden küçük olanlar p ile x'te örtüşür
    son = np.maximum(np.searchsorted(x1, k[xs, 2], side="left"), np.arange(n) + 1)
    adet = son - np.arange(n) - 1
    p = np.repeat(np.arange(n), adet)
    q = np.arange(len(p)) - np.repeat(np.cumsum(adet) - adet, adet) + p + 1
    a, b = k[xs[p]], k[xs[q]]
    kesisim = (np.maximum(np.minimum(a[:, 2], b[:, 2]) - np.maximum(a[:, 0], b[:, 0]), 0)
               * np.maximum(np.minimum(a[:, 3], b[:, 3]) - np.maximum(a[:, 1], b[:, 1]), 0))
    alan = (k[:, 2] - k[:, 0]) * (k[:, 3] - k[:, 1])
    iou = kesisim / np.maximum(alan[xs[p]] + alan[xs[q]] - kesisim, 1e-9)
    m = iou > esik
    i, j = np.minimum(xs[p[m]], xs[q[m]]), np.maximum(xs[p[m]], xs[q[m]])
    sira = np.argsort(i, kind="stable")
    return i[sira], j[sira]


def nms(kutular: np.ndarray, skorlar: np.ndarray, esik: float) -> np.ndarray:
    """Açgözlü NMS; tutulan indeksleri skor sırasıyla döndürür (eşitlikte ilk gelen).

    esik ≥ 0 olmalı (IoU'su 0 olan çiftler hiç bastırılmaz).
    """
    sira = np.argsort(-skorlar, kind="stable")
    canli = np.ones(len(sira), bool)
    if len(sira) > 1:
        i, j = _cakisan_ciftler(kutular[sira], esik)
        for a, b in zip(i.tolist(), j.tolist(), strict=True):
            if canli[a]:
                canli[b] = False
    return sira[canli].astype(np.int64)


def _dikis_birlestir(a, bolge_a, b, bolge_b, eksen: int, esik: float = 0.5) -> np.ndarray:
    """Komşu iki bölgenin (n, 6) tespitlerini, sınırda kesilen nesneleri tekleyerek birleştirir.

    Sınıra denk gelen nesneyi iki parça da yarım görür; iki yarının IoU'su düşük kaldığından
    NMS ikisini de bırakır ve nesne iki kez sayılır (K-046). Ortak şeritte kırpılmış hâlleri
    örtüşen (IoU ≥ esik), en az biri kendi parçasının iç kenarında kesik olan aynı sınıf çiftler
    tek kutu olur: ikisi de kesikse birleşimleri, yalnız biri kesikse bütün olan; skor en yükseği.
    eksen: 0 = yan yana (a solda), 1 = alt alta (a üstte).
    """
    if len(a) == 0 or len(b) == 0:
        return np.concatenate([a, b])
    alt, ust = bolge_b[eksen], bolge_a[eksen + 2]  # ortak şerit
    pay = 0.01 * (bolge_a[eksen + 2] - bolge_a[eksen])  # kenara değme payı
    ia = np.flatnonzero(a[:, eksen + 2] > alt)
    ib = np.flatnonzero(b[:, eksen] < ust)
    kesik_a = a[ia, eksen + 2] >= ust - pay
    kesik_b = b[ib, eksen] <= alt + pay
    ka, kb = a[ia, :4].copy(), b[ib, :4].copy()
    ka[:, eksen] = np.maximum(ka[:, eksen], alt)
    kb[:, eksen + 2] = np.minimum(kb[:, eksen + 2], ust)
    iou = iou_matrisi(ka, kb)
    iou[a[ia, 5][:, None] != b[ib, 5][None, :]] = 0.0
    iou[~(kesik_a[:, None] | kesik_b[None, :])] = 0.0
    ii, jj = np.nonzero(iou >= esik)
    a, at = a.copy(), np.zeros(len(b), bool)
    alinan = set()
    for n in np.argsort(-iou[ii, jj], kind="stable"):  # en iyi örtüşen önce, birebir
        i, j = ii[n], jj[n]
        if i in alinan or at[ib[j]]:
            continue
        alinan.add(i)
        at[ib[j]] = True
        x, y = a[ia[i]], b[ib[j]]
        if kesik_a[i] and kesik_b[j]:
            x[:2], x[2:4] = np.minimum(x[:2], y[:2]), np.maximum(x[2:4], y[2:4])
        elif kesik_a[i]:
            x[:4] = y[:4]
        x[4] = max(x[4], y[4])
    return np.concatenate([a, b[~at]])


@dataclass
class Parca:
    """Ön işlenmiş parça: modele hazır tensör ve sonucu kareye taşıma bilgisi."""

    no: int
    x0: int
    y0: int
    sekil: tuple[int, ...]
    tensor: np.ndarray
    oran: float
    kare_sekli: tuple[int, ...] = ()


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
        ham, ms = self.modeli_calistir(self.on_isle(goruntu))
        return self.son_isle_kare(ham), ms

    # Üç adım ayrı çağrılabilir: canlı hat bunları ayrı iş parçacıklarında yürütür (K-042).
    def on_isle(self, goruntu: np.ndarray) -> list[Parca]:
        """Taranacak parçaları keser ve modele hazırlar."""
        kutular = [(0, 0, goruntu.shape[1], goruntu.shape[0])]
        if self.parcalar != (1, 1):
            kutular = parca_kutulari(goruntu.shape, self.parcalar, self.ortusme)
        secili = range(len(kutular))
        if self.donusumlu:
            secili = [self._sira % len(kutular)]
            self._sira += 1
        parcalar = []
        for k in secili:
            x0, y0, x1, y1 = kutular[k]
            g = goruntu[y0:y1, x0:x1]
            tensor, oran = letterbox(g, self.girdi_boyutu)
            parcalar.append(Parca(k, x0, y0, g.shape, tensor, oran, goruntu.shape))
        return parcalar

    def modeli_calistir(self, parcalar: list[Parca]) -> tuple[list[tuple], float]:
        """Her parça için (parça, dets, etiketler) ve model çağrılarının toplam ms'i."""
        ham, toplam = [], 0.0
        for p in parcalar:
            t0 = time.perf_counter()
            dets, etiketler = self.oturum.calistir(p.tensor)[:2]
            toplam += (time.perf_counter() - t0) * 1000.0
            ham.append((p, np.asarray(dets), np.asarray(etiketler)))
        return ham, toplam

    def son_isle_kare(self, ham: list[tuple]) -> np.ndarray:
        """Parça sonuçlarını kare koordinatlarına taşıyıp birleştirir."""
        for p, dets, etiketler in ham:
            t = self.son_isle(dets, etiketler, p.oran, p.sekil)
            if self.parcalar == (1, 1):
                return t
            t[:, [0, 2]] += p.x0
            t[:, [1, 3]] += p.y0
            self._onbellek[p.no] = t
        nx, ny = self.parcalar
        bolgeler = parca_kutulari(ham[0][0].kare_sekli, self.parcalar, self.ortusme)
        satirlar = []
        for y in range(ny):  # önce satır içinde yan yana, sonra satırlar alt alta
            t, bolge = None, None
            for k in range(y * nx, (y + 1) * nx):
                yeni = self._onbellek.get(k, np.zeros((0, 6)))
                if t is None:
                    t, bolge = yeni, bolgeler[k]
                else:
                    t = _dikis_birlestir(t, bolge, yeni, bolgeler[k], 0)
                    bolge = (*bolge[:2], *bolgeler[k][2:])
            satirlar.append((t, bolge))
        t, bolge = satirlar[0]
        for yeni, b in satirlar[1:]:
            t = _dikis_birlestir(t, bolge, yeni, b, 1)
            bolge = (*bolge[:2], *b[2:])
        return self._birlestir(t)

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
