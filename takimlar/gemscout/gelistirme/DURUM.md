# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [faz-0/03-cpu-referans-hatti](adimlar/faz-0/03-cpu-referans-hatti.md)
**Son teslim:** 20 Aralık 2026 23.59 TSİ (değişmez)

## Fazlar

| Faz | Ad | Hedef tarih | Durum |
| --- | --- | --- | --- |
| 0 | Temel | 10 Ara | etkin |
| 1 | Model | 13 Ara | bekliyor |
| 2 | Hızlandırıcı | 16 Ara | bekliyor |
| 3 | Uygulama | 18 Ara | bekliyor |
| 4 | Teslim | 20 Ara | bekliyor |

## Faz 0 — Temel

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-iskelet](adimlar/faz-0/01-iskelet.md) | bitti | e575168 |
| [02-veri-ve-lisans](adimlar/faz-0/02-veri-ve-lisans.md) | bitti | (bu commit) |
| [03-cpu-referans-hatti](adimlar/faz-0/03-cpu-referans-hatti.md) | bekliyor | |
| [04-faz0-kapisi](adimlar/faz-0/04-faz0-kapisi.md) | bekliyor | |

## Açık konular

- Sahibin işleri: [SAHIP.md](SAHIP.md) (Actions henüz etkin değil: 10 Ara'da 0 koşu).
- Forumda sor: takım klasörü dışındaki CI iş akışı dosyası kabul edilir mi (K-003)?
- `kontrol.py` model gelene kadar HATA verir (test seti artık var); 03. adımda yeşile döner.
- PC'de TIDL derleme/emülasyonun 11.0 ile uyumu doğrulanmadı (faz 2'nin ilk adımı).

Durumlar: bekliyor · kısmi · bitti · atlandı · ertelendi

## Denendi, olmadı (en çok 5 satır)
- Test seti: yalnız yazar takma adı + küçük kutu filtresiyle araç görüntüsü çok az (2); araç kutusu sınırı %10'a, en az kutu 1'e çekildi.
- Mendeley Data API sorgusu oturumda izin almadı; aday faz 1'e.

## Devir notları (son 3)

### 01-iskelet — bitti (e575168)
- Ne var: src/gemscout/ (cikarim: oturum_ac/saglayici_sec, metrik: sonuc_dogrula/sonuc_yaz/gecikme_ozeti; veri, takip iskelet), src/degerlendir.py (henüz 1 döner), tests/, kur.sh, denetle.sh, CI (gemscout-test.yml), README
- Sıradaki adım kullanacak: `gemscout.cikarim.oturum_ac(model)`, `gemscout.metrik.sonuc_yaz(yol, sonuc)`, `veri.SINIFLAR`
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: K-011, K-012; denetle.sh'deki BEKLENEN_HATA=1 03'te 0 yapılacak
- Açık/sorun: kur.sh konteynerde eksikse iproute2 kurar (calistir.py internetsiz koşu için); CI ilk koşusu Actions etkinleşince görülecek (SAHIP #1)

### 02-veri-ve-lisans — bitti
- Ne var: training/test_seti_hazirla.py (Open Images → test-seti/ YOLO, belirlenimci), training/test_seti_elenen.txt (gözle eleme), test-seti/ (40 görüntü, atif.md), gelistirme/veri-ve-model.md, veri.COCO_ESLEME
- Sıradaki adım kullanacak: model URL+SHA256 ve ön işleme (BGR, 0–255, sol-üst letterbox 114, 416) veri-ve-model.md'de; ham ONNX ~/.cache/gemscout/model/ (konteyner geçici, yeniden indir)
- Çalıştır: `python3 training/test_seti_hazirla.py --sayi 40` (takım klasöründen)
- Karar: K-013…K-016
- Açık/sorun: test seti araç açısından zayıf (34 kutu); ağ izni eklendi: open-images-dataset.s3.amazonaws.com, software-dl.ti.com, downloads.ti.com, data.mendeley.com
