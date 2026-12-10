# gemscout — Claude Code çalışma kuralları

gemscout, T3 Gemstone Challenge · Edge AI yarışması için geliştirilen bir İHA/İKA algı
modülüdür: kamera görüntüsünde araç ve insan tespiti + takip; çıkarımın tamamı T3 Gemstone O1
(TI AM67A, C7x/MMA hızlandırıcı, TIDL) üzerinde, internetsiz. Ayrıntı: gelistirme/PROJE.md
(baştan sona okuma; gereken bölümü grep ile bul).

## Kapsam bekçisi (en önemli kural)
- Yalnızca `takimlar/gemscout/` altında değişiklik yap. Tek istisna
  `.github/workflows/gemscout-test.yml` (K-003). `olcum/`, `sablon/`, kök README'ye dokunma.
- Şartname esastır (özet: gelistirme/PROJE.md §2). Çelişki görürsen dur ve sor.
- Çıkarım yalnız kartta: bulut, uzak sunucu, harici hızlandırıcı yok. `degerlendir.sh`
  internetsiz çalışır; gereken her şey kurulum aşamasında hazır olmalı.
- Repoda ad soyad, e-posta, yüz, plaka, parola, erişim bilgisi bulunmaz (şartname md. 8).
  18 yaş altı kişilere ait veri hiçbir koşulda kullanılmaz.
- Üçüncü taraf model, veri seti, kütüphane: lisans metnini kaynağından oku, README'nin
  lisans bölümüne yaz. Lisansı belirsiz olan repoda yayımlanmaz (K-007); veri planı PROJE.md §6.
- Eğitim verisi `test-seti/`'ne girmez; ayrım betikle yapılır ve belgelenir.
- Ölçmediğin sonucu yazma. README'deki her sayı bir `sonuc.json`'dan gelir; hangi ortamda
  ölçüldüğü (x86 CPU, arm64 CPU, TIDL emülasyon, kart) yanında yazılır.

## Temel kurallar
- Aynı kod dört ortamda değişmeden çalışır: x86 CI, arm64 CI, PC TIDL emülasyonu, kart.
  `TIDLExecutionProvider` yoksa CPU'ya düş ve bunu `sonuc.json` → `ek_metrikler`'de bildir.
- Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04, Python 3.10) +
  t3-gem-o1-edgeai 11.0. Referans ortamda hazır gelen paketleri requirements.txt'ye yazma;
  yazdıkların sürüm sabitli ve aarch64 tekerleği olan paketler olsun.
- Model dosyası 100 MB'tan büyükse HuggingFace/Kaggle + `model/indir.txt` (SHA256).
- Belirlenimci çıktı: aynı test seti aynı `sonuc.json`'ı verir (zaman ölçümleri hariç).

## Komutlar (repo kök dizininden)
- `bash takimlar/gemscout/gelistirme/kur.sh`     (her oturumun BAŞINDA; konteyner geçici)
- `bash takimlar/gemscout/gelistirme/denetle.sh` (ruff + testler + kontrol.py + calistir.py; yalnız özet basar)
- `python3 olcum/kontrol.py --takim gemscout`
- `python3 olcum/calistir.py --takim gemscout`   (kartta `sudo` ile)

## Oturum düzeni

### Okuma sırası (yalnızca bunlar)
1. gelistirme/DURUM.md — sıradaki adım ve son devir notları
2. gelistirme/KARARLAR.md — kalıcı kararlar
3. gelistirme/adimlar/<faz>/<NN>-*.md — adımın tanımı
4. Devir notunda adı geçen ve dokunacağın dosyalar
Repoyu baştan sona tarama. `olcum/calistir.py`'yi okuma; `olcum/README.md` yeter.

### Tek adım
- Her oturum sıradaki adımı yapar; adım dosyasındaki "Kapsam dışı"na dokunmaz.
- Adım tek oturuma sığmıyorsa NNa/NNb olarak böl, DURUM'a ekle, yalnız NNa'yı yap.
- Emin olmadığında en makul seçeneği al, devir notuna yaz, devam et. Kalıcı etkisi olan
  seçim KARARLAR.md'ye de girer.
- Sahip en az müdahale istiyor (K-009). Yalnız şu durumlarda dur ve sor: ücret gerektiren
  bir şey; lisansı yeniden dağıtıma açıkça izin vermeyen bir kaynağı yayımlama; şartnamenin
  açıkça yanıtlamadığı bir kural; gelistirme/SAHIP.md'deki bir iş beklenen girdi olduğunda.
  Bekleyen sahip işi başka adımı engellemiyorsa sıradaki engelsiz adıma geç.

### Token disiplini
- Dosyaları hedefli oku (grep, satır aralığı); aynı dosyayı iki kez okuma.
- Uzun çıktıları /tmp'ye yaz, yalnız son satırlara ya da hatalara bak.
- Büyük dosyaları (model, görüntü, veri seti, eğitim logu) okuma; sayı/özet basan kısa
  komut kullan.
- Kullanıcıya son mesaj en çok 10 satır: ne yapıldı, test durumu, commit, sıradaki adım.

### main her zaman çalışır
- Adım bitince: denetle → commit → `git push origin main`. Pull request yok.
- Yarım kalan adım: testler yeşilse main'e, kırmızıysa `wip/<adim-adi>` dalına; DURUM'da
  "kısmi" ve devir notunda "Kalan" listesi.

### Devir notu (her adımdan sonra DURUM.md'de, en çok 8 satır)
```
### <adim-adi> — bitti|kısmi (<commit>)
- Ne var: <dosya/modül> (<ana işlev>), ...
- Sıradaki adım kullanacak: <arayüz>
- Çalıştır: <tek komut>
- Karar: <varsa; kalıcıysa KARARLAR.md'de>
- Açık/sorun: <varsa>
- Kalan: <yalnız kısmi adımda>
```

### DURUM.md bakımı
- Yalnız etkin fazın tablosu, SON 3 devir notu ve "Denendi, olmadı" (en çok 5 satır).
- Eskiler gelistirme/gecmis/<faz>.md'ye taşınır.
- Her fazın son adımı (kapı) sonraki fazın adım dosyalarını PROJE.md §5'ten yazar.

### KARARLAR.md
- Satır başına bir karar: `K-NNN | tarih | adım | karar | gerekçe`.
- Değişen karar silinmez; sonuna "→ K-MMM ile değişti" eklenir.

### Dil
- Repodaki her şey Türkçe (şartname md. 3): kod yorumları, commit mesajları, belgeler.
  Kod tanımlayıcıları İngilizce olabilir. Kullanıcıya Türkçe yanıt ver.

## Etkin faz
Faz 2 — Hızlandırıcı.
