# 04 — Kartta ölçüm (uzaktan ya da elde)

**Amaç:** Referans ortamda `sudo python3 olcum/calistir.py --takim gemscout` ile TIDL'li
ve yalnız-CPU sonuçlarını almak.

**Bağımlılık:** SAHIP #3/#6 (uzaktan erişim) ya da #7 (elde kart). Yoksa "ertelendi"; 05'e geç.

**Yapılacaklar**
- Kartta TIDL artefaktlarıyla (varsayılan) ve `GEMSCOUT_TIDL_ARTIFACTS=cpu` ile (CPU) iki koşu; 2×1 ve 3×2.
- K-029 kararı: 3×2'nin TIDL hızı yeterliyse (hedef ≥ 15 FPS model) varsayılan yapılır.
- README "Sonuçlar"a kart sütunları (ortam: kart, TIDL / kart, CPU).
- Erişim bilgisi repoya yazılmaz.

**Bitti sayılır:** Kart sonuçları README'de, sonuc.json'dan.

**Kapsam dışı:** kamera (faz 3).
