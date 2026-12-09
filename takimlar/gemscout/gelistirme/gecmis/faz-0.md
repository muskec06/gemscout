# Faz 0 — Temel (bitti, 2026-12-10)

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-iskelet](../adimlar/faz-0/01-iskelet.md) | bitti | e575168 |
| [02-veri-ve-lisans](../adimlar/faz-0/02-veri-ve-lisans.md) | bitti | 093d4c4 |
| [03-cpu-referans-hatti](../adimlar/faz-0/03-cpu-referans-hatti.md) | bitti | c55665b |
| [04-faz0-kapisi](../adimlar/faz-0/04-faz0-kapisi.md) | bitti | (kapı commit'i) |

## Taşınan devir notları

### 01-iskelet — bitti (e575168)
- Ne var: src/gemscout/ (cikarim: oturum_ac/saglayici_sec, metrik: sonuc_dogrula/sonuc_yaz/gecikme_ozeti; veri, takip iskelet), src/degerlendir.py (henüz 1 döner), tests/, kur.sh, denetle.sh, CI (gemscout-test.yml), README
- Sıradaki adım kullanacak: `gemscout.cikarim.oturum_ac(model)`, `gemscout.metrik.sonuc_yaz(yol, sonuc)`, `veri.SINIFLAR`
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: K-011, K-012; denetle.sh'deki BEKLENEN_HATA=1 03'te 0 yapılacak
- Açık/sorun: kur.sh konteynerde eksikse iproute2 kurar (calistir.py internetsiz koşu için); CI ilk koşusu Actions etkinleşince görülecek (SAHIP #1)
