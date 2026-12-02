# Görev: Başka bir mühendisin hazırladığı bulut mimarisini bağımsız olarak denetle

Bir CMPE 48A (Cloud Computing) dönem projesi için hazırlanmış GCP mimari belgesini **eleştirel bir hakem** olarak denetleyeceksin. Belgeyi yazan sen değilsin. Amacın onaylamak değil, **hataları, abartıları, eksikleri ve gereksiz karmaşıklığı** bulmak. Belgeyi beğenmek zorunda değilsin; hiçbir şeyi değiştirmeye de yetkin yok. Sadece rapor yaz.

## Okunacak dosyalar
- **Denetlenecek belge:** `/home/ibrahimnfy/Desktop/cmpe 48a/socialempires_tasarim/SocialEmpires_Cloud_Taslak.html` (v5). Aynı klasördeki `pvp_smoke.py` ve `ruffle_test.png` belgenin kanıtları.
- **Gereksinimler:**
  - `/home/ibrahimnfy/Desktop/cmpe48a_codex_bagimsiz/girdiler/CMPE 48A Term Project.pdf`
  - `/home/ibrahimnfy/Desktop/cmpe48a_codex_bagimsiz/girdiler/projectprompt.txt`: ilk paragraf bir öğrencinin arka plan sorusu; asıl gereksinimler Phase 1 bölümü ve ders transkripti.
- **Uygulama kodu:** `/home/ibrahimnfy/Desktop/cmpe48a_codex_bagimsiz/repo` (AcidCaos/socialemperors, branch `nerroth-rewrite`, commit 54df29e). Client SWF'leri `repo/assets/flash/` altında; `CWS` başlıklı olanlar zlib ile sıkıştırılmış, string araması için açılabilir.
- Daha önce kendi hazırladığın bağımsız rapor da var: `/home/ibrahimnfy/Desktop/cmpe48a_codex_bagimsiz/Codex_Cloud_Mimari.html` ve ham ölçümlerin `calisma/` altında. Kendi ölçümlerini kanıt olarak kullanabilirsin. Ama kendi tasarımını savunmak için değil, sadece belgedeki iddiaları kontrol etmek için.

Hiçbir dosyayı değiştirme. Repoyu çalıştırman gerekirse kopyasında çalıştır.

## Kontrol etmen gerekenler
1. **Kod iddiaları:** Belgedeki her somut iddiayı repoda doğrula: route'lar, state'in nerede tutulduğu, PvP akışı, HMAC kontrolü, `push_time`, config boyutu, O(N) komşu listesi, client'ın ayrı PvP path'leri kullanması vb. Yanlış ya da abartılı olanları dosya:satır kanıtıyla göster.
2. **GCP iddiaları:** Resmi dokümandan doğrula ve URL ver:
   - Global external ALB'nin tek URL map'te backend bucket + serverless NEG + standalone zonal NEG birleştirebilmesi
   - Zonal NEG'lerde dengeleme modu (RATE / UTILIZATION)
   - URL map'in POST body'ye göre yönlendirme yapıp yapamayacağı
   - Cloud Functions 2nd gen'in serverless NEG ile LB arkasına konabilmesi
   - Gateway / Ingress / standalone NEG seçimi
   - Yönetilen Prometheus'un varsayılan durumu
3. **Mimari kararlar:** Her bileşen için "gerçekten gerekli mi, yoksa sayı artsın diye mi var?" sorusunu sor. Özellikle şunları sert değerlendir:
   - game-api'nin **command-svc** ve **village-svc** olarak ikiye bölünmesi. Yük profilleri gerçekten farklı mı? Kodda kanıtı var mı? L7 bu ayrımı yapabilir mi?
   - config-svc ve pvp-svc ayrımları
   - Redis primary + replica (veri katmanının darboğaz olacağı varsayımı ve okuma/yazma oranı)
   - Prometheus / Grafana / redis-exporter
   - Üç Cloud Function (F1 telemetry'nin gerçek trafiği var mı, F2'nin gerekçesi, F3)
   - Locust MIG

   Bunun tersini de kontrol et: proje tanımının ve hoca transkriptinin istediği ama belgede **eksik** kalan bir şey var mı?
4. **Proje gereksinimleri:** PDF ve transkriptteki her zorunlu beklentinin belgede karşılığı var mı? Bir izlenebilirlik listesi çıkar.
5. **Tutarlılık:** Diyagram, tablolar ve metin birbiriyle çelişiyor mu? (Örn. bir bileşen bir yerde var, başka yerde yok; sayılar tutmuyor.)
6. **Fizibilite:** İki öğrenci bunu 3–4 haftada kurup sunumda açıklayabilir mi? En riskli 3 iş hangisi?

## Kurallar
- Her bulguya kanıt koy: `[kod: dosya:satır]`, `[çalıştırıldı: komut → sonuç]`, `[doküman: URL]` ya da `[gereksinim: belge §bölüm]`. Kanıtı olmayan bulguyu "şüphe" diye ayrı işaretle.
- Kibarlık için yumuşatma yapma. Ama doğru olan bir iddiayı da sırf bulgu üretmek için yanlış gösterme. Doğru bulduğun önemli iddiaları kısaca "doğrulandı" listesinde ver.

## Çıktı
Türkçe bir markdown raporu yaz: `/home/ibrahimnfy/Desktop/cmpe48a_codex_bagimsiz/DENETIM_RAPORU.md`. Bölümler:
1. **Özet hüküm:** 3–5 cümle.
2. **Bulgular tablosu:** önem (Kritik / Yüksek / Orta / Düşük), bölüm, iddia, sorun, kanıt, önerilen düzeltme. Önem sırasına göre.
3. **command-svc / village-svc bölmesi hakkında ayrı bir değerlendirme:** savunulabilir mi, değil mi, neden.
4. **Gereksinim izlenebilirliği:** karşılanan / kısmen / eksik.
5. **Doğrulanan iddialar:** kısa liste.

Son mesajında raporun özetini ver.
