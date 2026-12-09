# 01 — Asıl test seti (hava görüntüsü)

**Amaç:** Faz 0'daki sokak seviyesi kümeyi, İHA bakış açısına uygun, lisansı yeniden dağıtıma
açık ve eğitim verisinden bağımsız bir test setiyle değiştirmek (≤500 örnek, hedef 150–300).

**Yapılacaklar**
- Aday kaynaklar (sırayla): SAHIP #8 kendi çekimi varsa; Mendeley "Drone Imagery Object
  Detection - YOLO" (lisansı sayfasından oku; API izni yoksa sahibe sorma, sıradakine geç);
  Open Images'ta yüksek açılı sahneler (mevcut betik + "yukarıdan" ölçütü: küçük kutu
  yoğunluğu, kutuların alt yarıda toplanması vb.).
- `training/test_seti_hazirla.py`'yi kaynak seçeneğiyle genişlet; K-014/K-015 kuralları ve gözle
  denetim aynen geçerli; `test-seti/atif.md` güncellenir.
- Araç sınıfı en az %30 kutu payı hedefi; sağlanamazsa nedenini yaz.
- calistir.py ile yeni küme üzerinde hazır COCO modelinin sonucu → README (ortamıyla).

**Bitti sayılır:** Yeni test-seti/ repoda, kontrol.py uyarısız, calistir.py basarili.

**Kapsam dışı:** eğitim, VisDrone (yalnız eğitim, K-007).
