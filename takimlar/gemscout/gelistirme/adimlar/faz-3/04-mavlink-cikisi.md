# 04 — İsteğe bağlı: İHA/İKA'ya tespit çıkışı

**Amaç:** Tespit/iz sonuçlarını otopilot ya da yer istasyonuna iletmek (puanlamada uygulama
değeri). Zaman yetmezse "atlandı" yazılır.

**Yapılacaklar**
- Hafif seçenek: UDP üzerinden JSON satırları (`--udp host:port`); bağımlılık yok.
- MAVLink: pymavlink ile `DEBUG_VECT`/`NAMED_VALUE_FLOAT` ya da hedef bilgisi; aarch64 tekerleği ve
  lisansı (LGPL-3.0) okunup karar verilir; kurulmazsa yalnız UDP-JSON.
- Test: yerel UDP alıcısıyla birim testi.

**Bitti sayılır:** UDP-JSON çıkışı testli; MAVLink kararı KARARLAR'da.

**Kapsam dışı:** uçuş denetimi.
