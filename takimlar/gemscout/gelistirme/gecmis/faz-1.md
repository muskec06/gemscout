
### faz-1/01 ve 02 — 01 ertelendi, 02 bitti (5f7f6c1)
- Ne var: training/visdrone_donustur.py (VisDrone → YOLO + COCO JSON, maskeleme), training/ayrim_denetle.py (aHash yakın kopya denetimi), tests/test_egitim_verisi.py
- Sıradaki adım kullanacak: `visdrone_donustur.py --kaynak VisDrone2019-DET-train --hedef veri/train` → veri/train/{images,labels,coco.json}; `ayrim_denetle.py --test test-seti/goruntuler --egitim veri/train/images`
- Çalıştır: `python3 -m pytest -q takimlar/gemscout/tests`
- Karar: K-020 (01 ertelendi), K-021 (eşleme + maskeleme)
- Açık/sorun: 01 için SAHIP #8 çekimi ya da Mendeley adayının lisans doğrulaması gerekli
