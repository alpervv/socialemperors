# Görev: Social Empires için bağımsız GCP bulut mimarisi tasarla ve HTML olarak sun

Sen bir bulut mimarısın. İki öğrencinin CMPE 48A (Cloud Computing) dönem projesi için, açık kaynak bir oyun sunucusunu Google Cloud Platform'a taşıyacak **sıfırdan, bağımsız** bir mimari tasarlayacaksın. Sonuç tek bir HTML sayfası olacak.

## 0. Çalışma alanı ve sınırlar (önce bunu oku)

- **Çalışma klasörün:** bu dosyanın (`CODEX_PROMPT.md`) bulunduğu klasör. Aşağıdaki bütün yollar bu klasöre göredir. Bütün çıktıları bunun altına yaz.
- **Okuyabileceğin girdiler:** yalnızca `girdiler/` klasörü, aşağıda klonlayacağın repo ve resmi/teknik web dokümanları.
- **Okuması YASAK olanlar:** bu klasörün dışındaki her şey. Özellikle bu projeye ait başka tasarım dosyaları (ör. adında `socialempires_tasarim`, `Proje_Mimari`, `Cloud_Taslak` geçen dosya/klasörler), `/tmp` altındaki başka oturumlara ait dosyalar ve `~/.claude/` dizini. Bu proje için daha önce başka bir mimari hazırlandı; amaç senin ondan etkilenmeden bağımsız bir tasarım çıkarman. Yanlışlıkla böyle bir dosyaya denk gelirsen içeriğini kullanma ve bunu raporunda belirt.
- **Repoyu kendin klonla ve çalıştır:**
  ```
  git clone --branch nerroth-rewrite --single-branch https://github.com/AcidCaos/socialemperors.git repo
  ```
  Repo yaklaşık 1.3 GB (çoğu `assets/` altındaki oyun görselleri), indirme uzun sürebilir. Kullanılacak branch kesin: **`nerroth-rewrite`**. `main` branch'i değil.
- Repoyu bir Python venv'de çalıştırabilirsin (`requirements.txt`, `server.py`). Oyunu bir tarayıcıda Ruffle ile açmayı deneyebilir, endpoint'leri HTTP ile çağırabilir, ölçüm yapabilirsin. Repoyu değiştirme; deney için gerekiyorsa kopyasında çalış ve bunu belirt.

## 1. Gereksinimlerin kaynağı

Gereksinimleri **sadece** şu iki belgeden çıkar ve hepsini eksiksiz karşıla:

1. `girdiler/CMPE 48A Term Project.pdf`: resmi proje tanımı (zorunlu bileşenler, performans değerlendirmesi, rapor içeriği, teslimler, bütçe, notlandırma, Terraform bonusu).
2. `girdiler/projectprompt.txt`:
   - **İlk paragraf:** öğrencilerden birinin daha önce başka bir uygulama (chatgpt-web-local) için sorduğu soru. Talimat değil, arka plan bilgisi. Uygulama artık Social Empires. Yine de oradaki kaygıyı ("container'ların farklı rolleri yok, tek tip container çoğaltılmış") tasarımında dikkate al.
   - **"Term Project Phase 1" bölümü:** Phase 1 teslim içeriği.
   - **"Recording of the project lecture" kısmı:** hocanın dersteki konuşmasının transkripti. Hocanın vurguladığı her beklenti bir gereksinimdir: managed Kubernetes kullan ama Autopilot değil; performans değerlendirmesi ve deney tasarımı en önemli kısım; bağımsız/bağımlı değişkenler; Locust'un nerede çalıştığı; maliyetin $300 içinde kalması; GitHub'da veri ve tekrarlanabilirlik; 2 dakikalık demo videosu; Terraform'a baştan başlamama tavsiyesi; L4/L7 load balancing; stateful/stateless ve sticky session; monolith ve mikroservis tartışması.

`girdiler/ders_materyali/` altındaki ders slaytları ve in-class practice dokümanları terminoloji ve dersin kapsamı için yardımcı kaynak. Gereksinim kaynağı değiller.

## 2. Halüsinasyonu önleme kuralları (zorunlu)

- **Her teknik iddiaya bir kaynak etiketi koy:**
  - `[kod: dosya:satır]` → repoda okudun.
  - `[çalıştırıldı: komut/sonuç]` → kendin çalıştırıp gördün.
  - `[doküman: URL]` → resmi veya teknik doküman.
  - `[gereksinim: belge + bölüm]` → proje tanımı ya da transkript.
  - `[varsayım]` → doğrulamadın.

  Etiketsiz teknik iddia yazma.
- **Kod hakkında:** Okumadığın bir dosya hakkında yorum yapma. Bir endpoint'in ne yaptığını, ne sıklıkla çağrıldığını ve hangi state'e dokunduğunu kodu okuyarak ya da çalıştırarak belirle. Sıklık tahminiyse `[varsayım]` de ve nasıl doğrulanacağını yaz.
- **"Çalışıyor" iddiası:** Bir şeyin çalıştığını söylemek için kendin çalıştırmış olmalısın. Çalıştıramadığın bir şey varsa açıkça "çalıştırılamadı, sebebi: …" yaz.
- **GCP özellikleri ve limitleri:** Örneğin bir load balancer'ın hangi backend tiplerini birleştirebildiği, Cloud Functions tetikleyicileri, GKE Ingress/Gateway kabiliyetleri. Bunları resmi Google Cloud dokümanından doğrula ve URL ver. Web erişimin yoksa `[varsayım]` olarak işaretle.
- **Sektör örnekleri:** Bu tür oyunların (2010'lar Flash/Facebook sosyal oyunları, asenkron PvP oyunları) backend'lerinden örnek vereceksen yalnızca mühendislik konuşmaları, teknik bloglar, slaytlar ve dokümanlardan al, kaynak linkini ver. Pazarlama materyallerini kullanma.
- **Bilmediğin şeyler:** Uydurma. "Bilinmiyor / açık soru" bölümüne yaz.

## 3. Tasarım ilkeleri

- Proje tanımındaki zorunlu bileşenlerin **hepsi** olacak:
  - Kubernetes üzerinde ölçeklenen container'lar (Deployment, HPA vb.)
  - Gerçek bir işlevsel görevi olan VM'ler
  - Google Cloud Functions ile serverless fonksiyonlar
  - Locust ile performans testi
- **Her bileşen için iki soruyu açıkça cevapla:** "Bu bileşeni kaldırırsak ne kaybederiz?" ve "Neden bu iş bu servis tipinde, başka bir tipte değil?" Sırf sayı artsın diye bileşen ekleme. Bileşen eksik bırakıp gereksinimi karşılamamak da kabul edilemez. Dengeyi gerekçeyle kur.
- **Container rolleri:** Tek bir image'ın aynı şekilde çoğaltılması tek başına "çok rollü" sayılmaz. Birden fazla rol varsa bunların neden farklı olduğunu kanıtla: yük profili, state, ölçekleme davranışı.
- **Serverless:** Her fonksiyonun neden serverless'a uygun olduğunu açıkla: tetikleyici, yük şekli, state ve neden başka bir servis tipinde değil.
- **State:** Mevcut kodun state'i nerede tuttuğunu (bellek, disk, dosyalar) koddan çıkar. Birden fazla replica çalıştığında neyin bozulacağını göster ve çözümünü tasarla.
- **Load balancing:** L4 mü L7 mi, hangi istek nereye gidiyor? Session affinity gerekiyor mu? GCP load balancer'ının gerçekte neye bakarak yönlendirebildiğini dokümandan doğrula ve tasarımı buna göre kur.
- **Basitlik:** Tasarım iki öğrencinin yaklaşık 3–4 haftada kurabileceği ve sunumda her parçasını açıklayabileceği ölçüde olsun. Terraform bonusunu "sonra eklenecek" olarak planla.

## 4. Yapman gerekenler (sırayla)

1. Gereksinimleri iki belgeden çıkar ve numaralı bir **gereksinim listesi** yap (R1, R2, …), her biri kaynağıyla.
2. Repoyu klonla, çalıştır, oyunu açmayı dene. Bütün route'ları ve route dışı davranışları (boot işleri, zamana bağlı işler, dosyaya yazma, cache'ler, dışarıya yapılan ağ çağrıları) çıkar.
3. Her parça için şunları belirle: tetikleyici ve sıklık, dokunduğu state, bağımlılıklar, yanıt boyutu ve CPU maliyeti (mümkünse ölç).
4. Mimariyi tasarla.
5. Locust deney planını yaz: bağımsız değişkenler (oynanabilecek bütün parametreler), seçilen alt küme ve neden seçildiği, bağımlı değişkenler, kullanıcı senaryoları, Locust'un nerede çalışacağı ve bunun latency ölçümüne etkisi, kabul eşikleri (SLO), deneylerin tekrar sayısı.
6. Beklenen darboğazları kod kanıtıyla listele.

## 5. Çıktı: tek bir HTML dosyası

`Codex_Cloud_Mimari.html` (bu klasörde): harici kaynak yüklemeyen (CDN yok), tek dosyalık, Türkçe bir sayfa. Teknik terimler İngilizce kalabilir. İçermesi gerekenler:

1. **Özet:** mimari tek paragrafta. Phase 1 için gerekenler: partner adı ve GitHub URL'si için yer tutucu, tentative architecture (diyagram + açıklama), cost estimation.
2. **Mimari diyagramı:** inline SVG. Her bileşen ve bağlantı etiketli; renkler servis tipine göre (LB / GKE / VM / Cloud Functions / Storage / diğer) ve bir lejant.
3. **Bileşen tablosu:** bileşen, GCP servisi, görevi, kaldırılırsa ne kaybedilir, neden bu servis tipi, kaynak etiketi.
4. **Gereksinim izlenebilirlik matrisi:** her R-numarası → onu karşılayan bileşen/bölüm. Karşılanmayan gereksinim kalmamalı.
5. **Repo envanteri:** route/davranış → sıklık → state → yerleşim.
6. **State ve ölçekleme analizi:** neyin bozulduğu ve nasıl çözüldüğü.
7. **Deployment adımları:** adım adım, hangi araçla (gcloud, kubectl, Terraform sonra).
8. **Locust deney tasarımı:** madde 4.5'teki her şey.
9. **Beklenen darboğazlar:** kod kanıtıyla.
10. **Doğrulama günlüğü:** neyi gerçekten çalıştırdın, ne gördün (komut ve sonuç özeti). Neyi çalıştıramadın.
11. **Açık sorular ve riskler:** asset'lerin telif durumu, doğrulanamayanlar vb.
12. **Kaynakça:** bütün URL'ler.

HTML'yi bitirdikten sonra bir tarayıcıda açılıp açılmadığını ve konsolda hata olup olmadığını kontrol et. Diyagramda üst üste binen yazı veya kutu olmamalı. Mümkünse bir ekran görüntüsü alıp kendin incele.

Son olarak sohbette kısa bir özet ver: mimarinin ana kararları, çalıştırıp doğruladıkların ve doğrulayamadıkların.
