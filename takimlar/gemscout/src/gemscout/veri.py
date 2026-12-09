"""Test seti okuma ve ön işleme (03. adımda doldurulur)."""

from __future__ import annotations

# test-seti/siniflar.txt ile aynı sıra.
SINIFLAR = ("insan", "arac")

# COCO (0-79) sınıf numarası → gemscout sınıfı; listede olmayanlar atılır (veri-ve-model.md).
COCO_ESLEME = {0: 0, 2: 1, 3: 1, 5: 1, 7: 1}  # person; car, motorcycle, bus, truck
