# Kararlar

`K-NNN | tarih | adım | karar | gerekçe`

K-001 | 2026-12-09 | kurulum | Proje: İHA/İKA için araç-insan tespiti + takip; görev türü nesne tespiti | Şartnamedeki örnek alan; TIDL'de kanıtlı model ailesi; 11 günde yapılabilir
K-002 | 2026-12-09 | kurulum | Geliştirme belgeleri takım klasöründe (`gelistirme/`), repodaki her şey Türkçe | Şartname md. 3; takımlar yalnız kendi klasöründe değişiklik yapar
K-003 | 2026-12-09 | kurulum | Tek klasör dışı dosya: `.github/workflows/gemscout-test.yml` | Kart gelmeden x86 + arm64'te calistir.py koşusu; kural ihlali sayılırsa faz 4'te kaldırılır (forumda sorulacak)
K-004 | 2026-12-09 | kurulum | Kod, hızlandırıcı yoksa CPU'ya düşer; tek kod yolu | Aynı yazılım CI, emülasyon ve kartta çalışsın
K-005 | 2026-12-09 | kurulum | LICENSE: MIT, telif sahibi "gemscout" | Referans repo lisansı; repoda kişi adı bulunmaz (şartname md. 8)
K-006 | 2026-12-10 | gözden geçirme | İlk testler: COCO ön-eğitimli hazır model + Open Images V7 Person/Car alt kümesi | Görseller CC BY 2.0, etiketler CC BY 4.0; atıfla repoda yayımlanabilir; oturumdan indirilebiliyor
K-007 | 2026-12-10 | gözden geçirme | VisDrone yalnız eğitimde; görüntüleri repoya ve test-seti/'ne girmez | Depoda açık lisans yok, kopyalarda çelişkili lisans; yeniden dağıtım riski alınmaz
K-008 | 2026-12-10 | gözden geçirme | Sentetik (üretici model) görüntüler yalnız eğitime katkı; test ve demoda kullanılmaz | Şartname gerçek ortam ister; sentetik testle ölçülen başarım inandırıcı değil
K-009 | 2026-12-10 | gözden geçirme | Sahibe yalnız SAHIP.md'deki işler için başvurulur; lisans metni yeniden dağıtıma açıkça izin veriyorsa oturum kendisi karar verir | Sahip en az müdahale istiyor
K-010 | 2026-12-10 | gözden geçirme | Model dosyası 100 MB altındaysa repoda `model/` altında tutulur | HuggingFace hesabı gerektirmez; kurulum internetsiz de çalışır
