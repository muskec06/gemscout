"""Çıkarım oturumu: TIDL hızlandırıcısı varsa onu, yoksa CPU'yu kullanır (K-004).

Aynı kod x86 CI, arm64 CI, PC TIDL emülasyonu ve kartta değişmeden çalışır.
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

TIDL_SAGLAYICI = "TIDLExecutionProvider"
CPU_SAGLAYICI = "CPUExecutionProvider"
# TIDL derlenmiş model dizini bu değişkenle verilir; yoksa modelin yanındaki
# tidl/<model adı>/ kullanılır (faz-2/02). İkisi de yoksa TIDL denenmez.
ARTIFACT_DEGISKENI = "GEMSCOUT_TIDL_ARTIFACTS"
CPU_ZORLA = "cpu"  # GEMSCOUT_TIDL_ARTIFACTS=cpu: karşılaştırma için TIDL'i kapatır


def varsayilan_artifact_dizini(model_yolu: str) -> str:
    """model/x.onnx → model/tidl/x (derlenmiş artefaktlar modele özgüdür)."""
    ad = os.path.splitext(os.path.basename(model_yolu))[0]
    return os.path.join(os.path.dirname(model_yolu), "tidl", ad)


def saglayici_sec(
    mevcut: Sequence[str], tidl_artifact_dizini: str | None
) -> tuple[list[str], str]:
    """Kullanılacak sağlayıcı listesini ve CPU'ya düşüş nedenini döndürür.

    TIDL yalnızca sağlayıcı kuruluysa ve derlenmiş model dizini varsa seçilir.
    Neden boş metinse TIDL seçilmiştir.
    """
    if TIDL_SAGLAYICI not in mevcut:
        return [CPU_SAGLAYICI], "tidl_saglayici_yok"
    if not tidl_artifact_dizini:
        return [CPU_SAGLAYICI], "tidl_artifact_tanimsiz"
    if tidl_artifact_dizini == CPU_ZORLA:
        return [CPU_SAGLAYICI], "cpu_zorlandi"
    if not os.path.isdir(tidl_artifact_dizini):
        return [CPU_SAGLAYICI], "tidl_artifact_dizini_yok"
    if not any(ad.endswith("_tidl_net.bin") for ad in os.listdir(tidl_artifact_dizini)):
        # Boş/yarım dizinde TIDL sağlayıcısı açılır ama hiçbir katman hızlandırıcıya gitmez.
        return [CPU_SAGLAYICI], "tidl_artifact_bos"
    return [TIDL_SAGLAYICI, CPU_SAGLAYICI], ""


@dataclass
class Oturum:
    """onnxruntime oturumu ve kullanılan sağlayıcı bilgisi."""

    oturum: Any
    saglayici: str
    dusus_nedeni: str = ""
    girdi_adi: str = ""
    cikti_adlari: list[str] = field(default_factory=list)

    def ek_metrikler(self) -> dict[str, float]:
        """sonuc.json → ek_metrikler için sayısal sağlayıcı bilgisi (1: TIDL, 0: CPU)."""
        return {"tidl_kullanildi": 1.0 if self.saglayici == TIDL_SAGLAYICI else 0.0}

    def calistir(self, girdi: Any) -> list[Any]:
        return self.oturum.run(self.cikti_adlari, {self.girdi_adi: girdi})


def oturum_ac(model_yolu: str, tidl_artifact_dizini: str | None = None) -> Oturum:
    """Modeli açar; TIDL kullanılamıyorsa CPU'ya düşer."""
    import onnxruntime as ort

    if tidl_artifact_dizini is None:
        tidl_artifact_dizini = os.environ.get(ARTIFACT_DEGISKENI) or varsayilan_artifact_dizini(
            model_yolu
        )
    saglayicilar, neden = saglayici_sec(ort.get_available_providers(), tidl_artifact_dizini)

    secenekler: list[dict[str, str]] = []
    if saglayicilar[0] == TIDL_SAGLAYICI:
        secenekler = [{"artifacts_folder": str(tidl_artifact_dizini)}, {}]

    so = ort.SessionOptions()
    try:
        oturum = ort.InferenceSession(
            model_yolu, sess_options=so, providers=saglayicilar, provider_options=secenekler or None
        )
    except Exception:
        if saglayicilar[0] != TIDL_SAGLAYICI:
            raise
        oturum = ort.InferenceSession(model_yolu, sess_options=so, providers=[CPU_SAGLAYICI])
        neden = "tidl_oturum_hatasi"

    kullanilan = oturum.get_providers()[0]
    return Oturum(
        oturum=oturum,
        saglayici=kullanilan,
        dusus_nedeni=neden if kullanilan != TIDL_SAGLAYICI else "",
        girdi_adi=oturum.get_inputs()[0].name,
        cikti_adlari=[o.name for o in oturum.get_outputs()],
    )
