# Görev: Başka bir mühendisin hazırladığı bulut mimarisini bağımsız olarak denetle

Bir CMPE 48A (Cloud Computing) dönem projesi için hazırlanmış GCP mimari belgesini **eleştirel bir hakem** olarak denetleyeceksin. Belgeyi yazan sen değilsin. Amacın onaylamak değil, **hataları, abartıları, eksikleri ve gereksiz karmaşıklığı** bulmak. Belgeyi beğenmek zorunda değilsin; hiçbir şeyi değiştirmeye de yetkin yok. Sadece rapor yaz.

## Malzeme
Dosya sistemine erişimin YOK; shell komutu çalıştırmaya çalışma. Bütün malzeme bu mesajın sonunda: denetlenecek belgenin metni (diyagram etiketleri dahil), proje tanımı, ders transkripti ve ilgili kaynak kod dosyaları (satır numaralı). Kod kanıtlarını bu satır numaralarıyla ver. Web erişimin varsa GCP iddialarını ve fiyatları resmi dokümandan doğrula; yoksa "doğrulanamadı" yaz.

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
Raporu son mesajın olarak, Türkçe markdown formatında ver. Dosya yazmaya çalışma. Bölümler:
1. **Özet hüküm:** 3–5 cümle.
2. **Bulgular tablosu:** önem (Kritik / Yüksek / Orta / Düşük), bölüm, iddia, sorun, kanıt, önerilen düzeltme. Önem sırasına göre.
3. **command-svc / village-svc bölmesi hakkında ayrı bir değerlendirme:** savunulabilir mi, değil mi, neden.
4. **Gereksinim izlenebilirliği:** karşılanan / kısmen / eksik.
5. **Doğrulanan iddialar:** kısa liste.


---
# MALZEME 1: Denetlenecek belge (v5, metin hali)
```

Social Empires — GCP Mimari v5
Social Empires (nerroth-rewrite) — GCP Mimari v5
CMPE 48A term project · v5 · 15 Kasım 2026 · Phase 1 tentative architecture · Codex tarafından denetlendi (bölüm 11) · önceki sürümler: _v2_eski … _v4_eski
  v4 ilkesi: her bileşen ya kodda ölçülmüş bir farka ya da projenin bir şartına dayanıyor.
  L7 load balancer 4 pod havuzunu (command-svc, village-svc, config-svc, pvp-svc), bir bucket'ı ve bir fonksiyonu path'e göre ayırıyor. v5'te en büyük yükü taşıyan eski game-api, iki farklı yük profiline göre ikiye bölündü.
  Gözlem için Prometheus, Grafana ve redis-exporter ayrı bir node pool'da. Oyuncu state'i Redis primary + replica VM'lerinde; yük Locust MIG'inden geliyor.
  3 Cloud Function'ın üçü de on-demand, hiçbiri oyuncu verisine dokunmuyor.
  En zayıf halkalar dürüstçe işaretli: PvP doğrulama fonksiyonu opsiyonel; Redis'in darboğaz olacağı bir hipotez.
1. Mimari şeması
[DİYAGRAM ETİKETLERİ: Oyuncular | Tarayıcı + Ruffle (Flash) | client 1.4.07 | Locust MIG (başka bölge) | instance template, sabit N VM | 1 master + N−1 worker | yük karışımı: login / oyun / | saldırı ağırlıklı | sonuç CSV → bucket | External Application LB | global · L7 · URL map (elle kurulur) | /default01.static…/* | → backend bucket (+CDN) | …/get_game_config.php | → config-svc (RATE modu) | …/pvp/web/app.php/pvp/* | → pvp-svc | …/track_game_status.php, | sync_error_track, report_error | → serverless NEG → F1 | …/command.php → command-svc | /* geri kalan → village-svc | body'ye bakamaz → köy/ziyaret/ | rakip ayrımı village-svc'de | Cloud Storage — assets | 1.3 GB, 4.825 dosya + Ruffle JS · aynı alan adı | GKE Standard (zonal) | node pool "app" — 4 Deployment, her biri ayrı HPA | command-svc | command.php (~100 komut) | eşzamanlı oyuncuyla büyür | yazma ağırlıklı · en büyük | village-svc | köy/ziyaret/quest, login, | sayfalar, ranking, stub'lar | kayıtlı oyuncuyla büyür (O(N)) | config-svc | aynı image · 2.3 MB cevap | ~8.6 ms CPU/istek | Redis'e gitmez | HPA: CPU | pvp-svc | aynı image · rakip arama, | saldırı başla/bitir (kurban) | 2 oyuncuya yazma + kilit | → F2'yi çağırır (ops.) | backup CronJob (ops.) · gece redis-cli --rdb → GCS | node pool "monitoring" — ölçülen pod'lardan ayrı | Prometheus | 10–15 sn | çözünürlük, | CSV dışa | aktarım | Grafana | canlı | dashboard | (demo video) | redis- | exporter | komut/sn, | bellek, bağlantı | VM — Redis primary | AOF everysec | save: (kayıt JSON) | player: (özet hash) | pvp seviye ZSET, honor ZSET | TTL'li geçici PvP/paket verisi | tüm yazmalar + kendi kaydını | okuma + WATCH/MULTI burada | VM tipi = deney (hipotez) | VM — Redis replica | salt-okunur: komşu listesi, | başka köy ziyareti, ranking | gecikmeli okuma kabul | deney: replica açık/kapalı | Cloud Functions (2nd gen) — üçü de on-demand, oyuncu verisine dokunmaz | F1 telemetry-ingest | LB'den HTTP · client'ın | durum/hata raporları → log | trafik: sadece hata olunca | (Locust bunu taklit eder) | F2 pvp-validate (ops.) | pod'dan HTTP · saf hesap: | savaş sonucu → izinli ganimet | en zayıf gerekçe; pod→ | function bağlantısı için | F3 results-processor | GCS tetikli · yeni CSV → | p50/p95, RPS, hata özeti | + grafik PNG → bucket | (deney altyapısı) | Cloud Storage — sonuçlar | Redis yedekleri | Locust CSV + özetler | Prometheus dışa aktarımları | (→ GitHub) | Cloud Monitoring/Logging | LB latency, node/VM metrikleri, | F1 olay logları, function | instance + cold start | (gecikmeli; ekran görüntüsü) | serverless NEG | okuma | replikasyon | pvp-svc → F2 (pod → function) | Locust CSV yüklenir → F3'ü tetikler]
  Load balancerKubernetes (GKE)VM (Compute Engine)
  Serverless (Cloud Functions)Cloud Storage
2. Bileşenler: neden var, kaldırılırsa ne kaybedilir
Oyun kodunun route'larını ayrı havuzlara bölerken üç kriter kullandık: (1) farklı bir yük profili var mı, (2) L7 path'ten ayırabiliyor mu, (3) ayrı havuzu besleyecek kadar trafik var mı.
   | Bileşen | Neden var | Kaldırılırsa
   | L7 LB (elle kurulan global ALB) | Bucket, fonksiyon ve 4 pod havuzunu tek URL map'te path'e göre ayırıyor; her pod havuzuna ayrı RATE limiti (pod başına saniyede en fazla X istek; zonal NEG backend'leri UTILIZATION modunu desteklemiyor, doküman). GKE Ingress bucket ile serverless NEG'i birlikte bağlayamadığı için pod'lar standalone NEG ile ekleniyor. | Ayrı ölçekleme ve aynı alan adından asset sunma (CORS) kaybolur.
   | command-svc (aynı image) | Oyuncunun her aksiyonu tek bir endpoint'e gidiyor: command.php. Kaydı oku → değiştir → yaz. (1) Eşzamanlı oyuncu × aksiyon sayısıyla büyüyor, darboğazı DB yazması. (2) Ayrı path. (3) En yüksek trafik. İçindeki ~100 komut tipi POST body'de olduğu için L7 daha fazla bölemiyor; bu havuz bölünmez, HPA ile yatay ölçeklenir. | Oyun oynanamaz.
   | village-svc (aynı image) | Köy yükleme, komşu ziyareti, quest haritası, PvP rakibinin köyü (get_player_info.php) ve login, sayfalar, ranking, graveyard, friends, stub'lar. (1) Login/ziyaret sayısı + kayıtlı oyuncu sayısıyla büyüyor: her köy cevabı bütün oyuncuların komşu listesini içeriyor (O(N)). (2) Ayrı path. (3) Her login ve her ziyarette. | Login dalgası ve büyüyen oyuncu sayısı oyun içi komutların latency'sini etkiler. Bu bir hipotez; Deney A ölçüyor.
   | config-svc (aynı image) | (1) Profil farklı: 2.3 MB cevap, ~8.6 ms CPU, Redis'e gitmiyor. Diğer istekler küçük ve Redis'e bağlı. (2) Ayrı path. (3) Her oyun yüklemesinde 1 istek. | Login dalgası village/command havuzlarının CPU'sunu yer ve oyun içi isteklerin latency'si artar. Bu bir hipotez; Deney A bunu ölçüyor.
   | pvp-svc (aynı image) | (1) Seyrek ama pahalı: rakip arama, iki oyuncuya yazma, kilit beklemesi. (2) Client'ın kendisi ayrı bir PvP servis path'i kullanıyor: 1.4.07 SWF'inde pvp/web/app.php/pvp/enemy, …/attack/begin, …/attack/end, …/pool/* string'leri var (biz çıkardık). Orijinal oyunda da PvP ayrı bir uygulama olarak görünüyor. (3) Saldırgan oranına bağlı. | Kilit beklemeleri oyun döngüsüyle aynı havuza karışır. Not: saldıranın kendi kaynakları command.php içindeki *_attack_new komutlarıyla güncelleniyor, rakibin köyü de body parametresiyle village-svc'ye gidiyor. PvP iki havuza dağılıyor; state Redis'te olduğu için sorun değil.
   | Prometheus | Hoca dersteki konuşmada Cloud Monitoring için "veriler gecikmeli geliyor" ve "CSV dışa aktarmak zor olabilir" dedi, ayrıca "verileriniz de repoda olmalı" dedi. Prometheus 10–15 sn çözünürlük ve dışa aktarılabilir veri sağlıyor. | Deney verisi gecikmeli ve ekran görüntüsüyle sınırlı kalır.
   | Grafana | Demo videosunda "dashboard'u gezip performansı açıklama" beklentisi; deney sırasında canlı izleme. | Video ve canlı izleme zayıflar.
   | redis-exporter | Veri katmanının darboğaz olup olmadığını Redis'in kendi metrikleriyle göstermek (komut/sn, bellek, bağlantı). | Redis hakkında sadece VM CPU'sundan çıkarım yapılabilir.
   | backup CronJob (ops.) | Gece redis-cli --rdb ile yedeği bucket'a koyuyor; Kubernetes'in Deployment dışı bir iş tipi. | Yedek VM'deki cron'a taşınır; mimari bozulmaz.
   | Redis primary VM | Bütün oyuncu state'i. Pod'ların stateless olmasını ve replica sayısının artabilmesini sağlıyor; VM şartına gerçek bir görev veriyor. | Birden fazla pod doğru çalışamaz (bölüm 4).
   | Redis replica VM | Okuma ağırlıklı ve gecikmeye toleranslı işler (komşu listesi, başka köy ziyareti, ranking) replica'dan okunuyor. Sınırı: replica sadece okumaları rahatlatır. Playfish de yazmalar baskın olduğu için 1 master + 12 read replica'dan shard'lamaya geçmişti. | Okumalar primary'ye döner. Fark çıkmayabilir; Deney C bunu ölçüyor.
   | Locust MIG | Hoca laptop'ın yetmeyebileceğini söyleyip dağıtık Locust önerdi, VM template ve MIG'den de bahsetti. Sabit boyutlu; worker sayısı = üretilebilen yük. Ayrı bölgede, raporda ağ gecikmesi etkisi belirtilecek. | Yük üretimi laptop'a kalır, ağ gecikmesi ölçüme karışır.
   | F1 telemetry-ingest | Client'ın durum ve hata raporlarını (bugün server bunları çöpe atıyor) log'a yazıyor. On-demand, DB'siz. Dürüst not: 1.4.07 ve 0.9.26b ile tutorial ekranında bekleyen 3'er dakikalık oturumlarda, tarayıcının ağ kaydına göre client bu endpoint'leri hiç çağırmadı. Muhtemelen sadece hata ve senkron sorunlarında çağrılıyor; aktif oyunda doğrulanmadı. Locust senaryosu, client'ın davranışını taklit edip hata aldığında bu raporu gönderecek. | Hata raporları kaybolur; mimaride LB → function bağlantısı kalmaz.
   | F2 pvp-validate (ops.) | Saldırı başına on-demand, saf hesap (savaş sonucu → izin verilen ganimet). En zayıf gerekçe: iş çok küçük, ağ çağrısının maliyeti işin kendisinden büyük olabilir. Mimaride pod → function bağlantı tipini göstermek için var; maliyeti latency deneyinde ölçülür. | Bu bağlantı tipi gösterilmez; oyun etkilenmez.
   | F3 results-processor | Bucket'a düşen her Locust CSV'si için otomatik özet ve grafik üretiyor. On-demand, saf (girdi CSV, çıktı özet). Oyunun değil deney altyapısının parçası, ama raporun verisini ve tekrarlanabilirliği doğrudan üretiyor. | Özetler elle çıkarılır.
Ayrılmayanlar
  command.php'yi komut tiplerine göre bölmek: Komut tipi POST body'de, GCP L7'si göremiyor. Bölmek için body'yi okuyan ayrı bir router servisi gerekir (fazladan ağ adımı ve yeni bir darboğaz). Bütün komutlar aynı oyuncu kaydına yazdığı için yük azalmaz, kilit yarışı servisler arasına taşınır. Doğru araç HPA ile yatay ölçekleme.
  web, social-svc, avatar: Login/sayfa, graveyard/friends ve avatar istekleri seyrek; ayrı bir havuz çoğu zaman boş durur. Avatar ayrıca oyuncu kaydından okuyor ve aynı server'a geri istek atıyor (avatars.py:25–29). Hepsi village-svc'de.
  Config ya da quest için fonksiyon: Config dict'i komut doğrulamada da kullanılıyor (op.py), süreç içinde kalmalı. Quest haritaları image'daki dosyalar.
  Pub/Sub, ayrıca PostgreSQL, periyodik işler için fonksiyon: Kodda bunları gerektiren bir iş yok.
3. Kanıtlar (kendi çalıştırdıklarımız)
    Yeni imparatorluk → Ruffle içinde oyun açıldı. Konsol hatası yok.
       | Ne | Sonuç
       | HTTP-only akış (pvp_smoke.py) | Kayıt, köy, ziyaret, HMAC imzalı komut, bozuk HMAC'e 403, PvP saldırısı (kurbanın kaynakları düştü, shield ve attack log yazıldı).
       | Config cevabı | 2.32 MB; gzip ile ~170–180 KB; imzalama dahil ~8.6 ms CPU (yerel makinede, ajan ölçtü).
       | Client SWF string'leri (1.4.07) | Ayrı PvP servis path'leri ve get_enemy_new/begin_attack_new/end_attack_new komutları ikisi birden var. 0.9.26b'de PvP servis path'i yok.
       | Telemetry (tutorial'da bekleyen 3 dk × 2 sürüm, tarayıcı ağ kaydı) | Client track_game_status / sync_error_track çağrısı yapmadı. F1'in trafiği hata olduğunda ve Locust'un taklidiyle oluşur. Aktif oyunda tekrar bakılacak.
       | Komut sıklığı | push_time=30 (ruffle.html). Boşta bekleyen 3 dk'lık oturumda sadece 1 command.php geldi; yani 30 sn sabit bir oran değil, kuyrukta komut varken boşaltma aralığı. Aktif oyunda ölçülecek.
       | Saldıranın honor'ı | Sadece bellekte güncelleniyor, diske yazılmıyor. Redis refactor'ıyla birlikte düzelir.
4. State ve ölçekleme
  Bugün kayıtlar, PvP havuzu, rakip arama sonucu, devam eden saldırı ve paket durumu process belleğinde (sessions.py). Birden fazla pod çalışırsa her pod'un kopyası ayrışır. PvP ve komşu yardımı başka oyuncunun kaydına yazdığı için session affinity de çözmez; state'in Redis'e taşınması şart.
  Flask session imzalı bir cookie içinde taşınıyor, sticky session gerekmiyor. Ancak secret_key sadece __main__ altında ayarlanıyor; pod başına birden fazla süreç için gunicorn'a geçerken bu bir env variable'a taşınmalı.
  Shop, darts ve event rotasyonu zamandan türetilen bir seed kullanıyor; bütün pod'larda aynı çıkıyor (TZ=UTC ile).
  Boot'ta bütün kayıtların yüklenip yeniden yazılması kalkıyor; yoksa HPA ile açılan her pod yavaş açılır.
5. Deney tasarımı
   | Deney | Bağımsız değişken | Ne öğreniriz
   | A — Havuz düzeni (L7'nin değeri) | Tek havuz / command+village ayrı / + config-svc ayrı / + pvp-svc ayrı (4 havuz) × login / oyun / saldırı ağırlıklı yük karışımı | Derste konuşulan "monolith mi, ayrık mı" sorusunun ölçülmüş cevabı. Bölme fayda sağlamazsa o da bir bulgu.
   | B — Ölçek | Eşzamanlı oyuncu × kayıtlı oyuncu sayısı | Yük mü, veri büyüklüğü mü belirleyici? Komşu listesi gibi O(N) işler ne zaman öne geçiyor?
   | C — Veri katmanı (hipotez) | Redis VM tipi; replica açık/kapalı | Hocanın "VM kapasitesi" örneği. Oyuncu başına komut ~30 sn'de 1 olduğu ve ajanın bulduğu darboğazların pod tarafında olduğu için sonuç düz çıkabilir; bu da "darboğaz burada değil" bulgusudur.
   | D — Pod içi | Pod başına süreç sayısı (1/2/4, gunicorn), CPU request, HPA hedefi ve min/max | GIL ve HPA sinyali, ölçekleme gecikmesi.
   | E — Ağ | Config gzip açık/kapalı, CDN açık/kapalı | Login latency'si, egress maliyeti.
   | F — Serverless | F1/F2 min instances 0/1, concurrency | Cold start'ın etkisi; F2'nin saldırı latency'sine maliyeti.
Bağımlı değişkenler: p50/p95/p99 latency, RPS, hata oranı (Locust); pod/node/VM CPU-RAM, replica sayısı (Prometheus + Cloud Monitoring); Redis komut/sn ve bellek (redis-exporter); fonksiyon instance sayısı ve cold start. Her deney en az 3 kez tekrar edilecek; ham veri ve özetler GitHub'a konacak.
6. Beklenen darboğazlar
  Config cevabı: pod başına tek süreçle saniyede ~100 istekte tavan. Login ağırlıklı yükte bant genişliği ve egress'i domine eder.
  command.php: her pakette 10–40 KB'lık kaydın tamamı okunup değiştirilip yeniden yazılıyor.
  Oyuncu sayısıyla büyüyen işler: komşu listesi, login ve oyun sayfası bütün oyuncuları tarıyor. Kayıtlı oyuncu sayısı arttıkça öne geçer.
  Diğerleri: get_up_data.php bir worker'ı 10 sn'ye kadar tutabiliyor; komut başına log satırı log hacmini şişirebilir.
7. Araştırma özeti (pazarlama dışı kaynaklar)
   | Bulgu | Kaynak
   | Playfish: HAProxy → stateless Jetty; MySQL'de oyuncu başına tek BLOB, yazmalar %60; 1 master + 12 read replica yetmeyince (yazma baskın) shard'lara geçtiler; async yazma; CDN. | High Scalability
   | Wooga: client ~2 sn'de 1 çağrı, yazma >%90; "data layer asıl teknik sorun"; yazma ağırlıklı veri Redis'e. | Erlang Factory 2011, Redis to the Rescue
   | Zynga: memcached + MySQL ikilisini kalıcı key-value (Membase) ile birleştirdi. | HN, InfoQ
   | Socialpoint (bu oyunun yapımcısı): Dragon City'de Redis'i kuyruk, geçici veri, sıralama kilidi ve session için kullandı. | Redis Everywhere
   | Serverless oyun backend'lerinde kritik yolda değil; telemetry/analytics ve async işlerde kullanılıyor. | AWS Games Industry Lens
   | Global ALB tek URL map'te bucket, serverless NEG ve zonal NEG'e yönlendirebiliyor; ama bir backend service içinde serverless NEG başka tiple karışamaz. Dış LB'ye GKE pod'ları standalone NEG ile ekleniyor. | ALB, Serverless NEG, Standalone NEG
   | Ruffle, Flash'ın crossdomain.xml modelini değil, tarayıcının CORS'unu uyguluyor. | Ruffle
   | Pod başına 1 süreç mi çok süreç mi tartışmalı: tek süreçte HPA sinyali temiz, çok süreçte kuyruk daha az. | ADR-014, Puma
8. Kodda değişecekler
  State → Redis (save:, player:, ZSET'ler, TTL key'ler, WATCH/MULTI); okuma ağırlıklı işler replica'dan.
  Boot'ta bütün kayıtları yükleme ve yeniden yazma kalkar.
  Dinlenen adres ile client'a verilen genel adres ayrılır; staticUrl bucket path'ine; secret_key env'den; gunicorn.
  Dört havuzda da /metrics endpoint'i (Prometheus).
  F1 (log yazma), F2 (ganimet hesabı, ops.), F3 (CSV özeti) fonksiyonları.
  Locust: önce POST / ile cookie, sonra HMAC imzalı akış; PvP için seviye 8+ oyuncular; hata alınınca client gibi sync_error_track gönderme.
10. Açık noktalar
  Prometheus: Self-hosted planlandı. GKE'nin yönetilen Prometheus'unun (Managed Service for Prometheus) cluster'da varsayılan olarak açık olup olmadığı kontrol edilecek; açıksa ikisinden biri seçilecek.
  Komut sıklığı: 30 sn tarayıcı devtools'ta doğrulanacak; Locust senaryosu buna göre kurulacak.
  Telemetry: Client'ın bu endpoint'leri hangi durumlarda çağırdığı daha uzun bir oyun oturumunda doğrulanacak.
  Asset telifi için hocaya tek satırlık onay sorusu; partnerle geçiş kararı.

```
# MALZEME 2: Proje tanımı (PDF metni)
```
                             CMPE 48A
                         CLOUD COMPUTING

                             TERM PROJECT




In this project, you are expected to design, implement, and evaluate a
cloud-native architecture using a commercial Cloud Service Provider
(Google Cloud Platform – GCP). You will integrate containerized
workloads, virtual machines, and serverless functions to create a
complete, scalable, and efficient system.




Scope & Requirements

You are not required to write application code from scratch. You may
reuse projects from earlier coursework or use open-source code from
repositories (e.g., GitHub). However, the entire cloud-native design
and implementation must be your original work.

Your architecture must include all of the following:

  1. Containerized workloads on Kubernetes, deployed in a scalable
     manner (e.g., using Deployments, HPA).
  2. Virtual Machines, integrated into your system and serving a
     functional role.
  3. Serverless Functions, implemented using Google Cloud Functions.

Performance Evaluation of your design

  ●   You must design performance tests to evaluate the behavior of
      your system under realistic workloads.
  ●   Use Locust to simulate realistic user behavior and generate
      traffic.
  ●   Identify relevant independent and dependent variables (e.g.,
      request load, response time, CPU utilization).
  ●   Collect and interpret metrics such as:
         ○ Request latency
         ○ Throughput (requests per second)
         ○ Resource usage (CPU, memory)
         ○ Error rates under load
Technical Report Requirements

You will submit a report that documents your entire work. It should
include:

  ●   A cloud architecture diagram
  ●   A description of each component and how they interact
  ●   A step-by-step explanation of the deployment process
  ●   Locust experiment design and parameter configurations
  ●   Visualized performance results (e.g., charts, graphs)
  ●   A clear explanation of the observed results, supported by
      reasoning and performance metrics
  ●   A cost breakdown demonstrating compliance with the $300 GCP trial
      budget




Project Deliverables

Your submission must include:

  ●   A fully working system deployed on GCP
  ●    A comprehensive term project report (as described above)
  ●    A demo video showcasing your system in action (maximum 2
      minutes)
  ●    A GitHub repository containing:
         ○ Application source code
         ○ All deployment scripts/manifests (e.g., Kubernetes YAMLs,
           Terraform, etc.)
         ○ Locust test scripts
         ○ A README.md file with clear instructions to replicate your
           setup




Cloud Platform & Budget Constraints

  ●   You are required to use Google Cloud Platform (GCP).
  ●   You must stay within the $300 free trial credit for all resources
      used.
  ●   You are responsible for monitoring and optimizing your spending.
Bonus Challenge (Optional)

You may earn bonus points if you use Terraform to implement your cloud
infrastructure using Infrastructure as Code (IaC). This demonstrates
advanced DevOps practices and improves system reproducibility.




Grading Criteria
              Component               Weigt




Technical report content              45%


In class presentation quality         25%


GitHub repo organization and          15%
reproducibility

Demo video clarity and presentation   15%
quality




Bonus: Terraform-based deployment     +5%
```
# MALZEME 3: projectprompt.txt (ilk paragraf arka plan; Phase 1 + transkript gereksinim)
```
I am planning to use a variation of this application for my cloud comptuing project: CMPE 48A Term Project.pdf saved at the project root. Long story short, the instructor expects a fairly complex codebase deploying which on the cloud with an efficient architectire would require utilizing multiple containers, VMs, load balancers, serverless functions. My question is that is this application by itself enough? My plan was to put each account in a separate container and have a VM as load balancer to decide which request goes to which account and add bunch of other functionalities for the sake of using serverless functions. I think the issue with this design is that containers do not have multiple roles, it just one type of container multiplied. Note that many features we would implement hasn't been implemented yet such as creating image or uploading a file. Provide a roadmap for us, think like our instructor instead of an agent trying to salvage our situation. We need these for phase 1.


Term Project Phase 1
Completion requirements
Opened: Tuesday, 10 November 2026, 12:00 AM
Due: Wednesday, 18 November 2026, 10:00 PM
A short report containing

- Your Partner's name

- Your Application code: Give Github URL

- Your Tentative Cloud Architecture (Diagram + Explanation)

- Cost Estimation



Recording of the project lecture after about 20 minutes in (transcription may not be accurate):
Speaker 1: ...services don't have these knobs and therefore uh from cloud perspective maybe you can just like uh like put a lot of effort and see the latency maybe, maybe, but uh therefore uh you can include such things uh but we don't really need them uh most of the time.

Speaker 2: Can I ask another question?

Speaker 1: Yes, please.

Speaker 2: Uh like can we use uh Google's managed Kubernetes uh service like Amazon's E uh...

Speaker 1: Okay, that's also a good question. Uh yes, you can use, and that this is what we are uh like uh considering when we say Kubernetes. Uh for those who who like uh who haven't played with uh managed Kubernetes versus the normal Kubernetes, managed Kubernetes is on these cloud service providers they provide Kubernetes as a service, uh but uh you can see the nodes. Uh it's like um like already like uh installed version kind of, and sometimes it's uh much easier to manage, okay? Uh uh that will be the case uh for this uh project. If you want, of course, I don't know why would you want that, uh maybe to learn uh installing Kubernetes better, you can of course get these virtual machines and like install your own Kubernetes, so on, so forth. But I don't think uh like uh like you can do it in your spare time. I advise you to use the managed one. However, uh like that's an important point, these managed services sometimes have um like ultra-managed modes, for instance in uh in Google it's called the Autopilot, okay? Where when you don't use it like it like uh puts some of the nodes into hibernate, it does uh like some further optimizations. So please don't use it in Autopilot mode because um uh like one objective that we have here is that you have like uh like you gain experience with Kubernetes. In Autopilot, like you wouldn't gain that much and it would be very difficult for you to debug, okay? So my answer is like you will use managed Kubernetes service, but not the ultra-managed one, okay? And like uh new services, new configuration parameters appear every day. Uh so if if there are like uh new Kubernetes variants or others uh and if you are not sure if there's something super managed, then you can always contact me, okay? Right. Uh so here um like coming up with an architecture is one thing, but generally there are like infinitely many possibilities for a given uh like uh software, okay? So uh we have to understand that like uh that's a good design, okay? I'm not expecting ultimate good designs uh from you, but there is something that I expect in this term uh project is to be able to do the performance evaluation of your system, okay? So if you show the bottlenecks uh of your system, uh then that's good enough, okay? You don't need to come up with the uh like uh superb design, right? Now, what is the performance evaluation? So that's gonna be the most important part of your presentation. Uh you will present this in class, but also uh you will have um uh a term project, okay? Uh you have to design experiments, so it's gonna be uh basically experiment design. In experiment design, uh first you have to know what you can play with, okay? So in in a certain place in your uh report, you should say, in my system I can play with this one, two, three, four, five, six, like 11 parameters, okay? Uh that depends, okay, okay, for instance what serverless system you are using, what uh Google allows you to change, so on, so forth. And um you can do some preliminary experiments playing with those uh with Locust to see uh the results, so on, so forth. But at the end, uh if you play with everything, you cannot understand the behavior. So with after you've done some preliminary work, you like uh select a a subset of these parameters, okay, uh which you think is crucial for your system, okay? Maybe uh I don't know, let's assume that's not an ideal design, but uh the VM, there is a single VM uh that uh serves your UI, and then the UI like passes this uh to backend, okay? Then definitely the VM capacity is an important parameter, okay? Um right. So once you identify the independent and dependent uh variables, of course you have to have the metrics uh for uh like uh understanding what's going on. Of course, uh like we have like one metric for default, uh that's the latency um observed by the end user, okay? So that's also important when you design your experiment because uh where this end user be? Your end user will be uh Locust or something similar, okay? If that Locust is on the uh cloud, yeah, if it's here as well, then that's not gonna be maybe super realistic uh in terms of the latency. But if you have problems with putting the stress load, because it's not easy to like stress load this a lot because you have as you have seen in the in-class practice, this Locust, ab, whatever you use, also consumes a lot of like computation, so on, so forth, and maybe your laptop may not be enough to like uh really uh stress this thing up, okay? Then you can come up with distributed Locust systems where you create in maybe other regions uh this uh Locust uh like uh systems. Or like like as a last resort, you can put the uh Locust here, uh but then in your report you have to be uh like careful about that this experiment um like excludes the uh like networking delay, internet delay, uh so on, so forth, okay? Because if you are here in Istanbul and if your server is like in North America, like uh like even if you have a super efficient system, like you would have like something around uh 50 to 100 milliseconds just like for the propagation and like um like network processing delay, okay? Yes.

Speaker 2: Uh do we have to collect these logs and metrics into a uh platform like New Relic or Grafana, or...

Speaker 1: Uh that would be great, but uh this uh system uh this definition does not force you. Uh but you have to have a way, so you have to like in your GitHub repo, uh not only you should have the uh code, uh your uh project report, so on, so forth, but also you have to have your data as well.

Speaker 2: Okay. Also my other question is uh it says resource usage, CPU and memory. Uh is it okay to measure the uh resource usage of each service uh instead of each uh Kubernetes node? Uh like each...

Speaker 1: Okay, okay. Uh what you are asking is like uh where should I get these metrics from?

Speaker 2: Yes.

Speaker 1: Okay, so in a live system we can get like a lot of metrics are flowing, okay? So we have to choose the right metrics to look at, okay? So as you said, uh like these Kubernetes works on nodes, okay? Uh the utilization, CPU utilization of these nodes is something, but of also there are uh like things coming from the pods, so on, so forth, okay? So where should we look at? So that's a very good question. The answer is like uh how you design your experiment, what are you looking at, okay? Uh depending on the case, um maybe the CPU utilization of these nodes may not be that relevant, okay? Then you don't look it look at it. Or as you shall see, this is gonna be an organic uh like uh process for you. Um maybe at first like you think just looking at this CPU and RAM of uh the Kubernetes pods and uh couple of VMs would be enough, but then you see some uh bottleneck and you can't explain it, then you think about, hmm, maybe the nodes can be the problem, and you you may uh like uh decide to look at those as well, okay? So this is gonna be uh where to look at, so this is a performance debugging problem. Therefore, you should look at where uh the info is relevant for your explanation. Okay. Uh so of course other things is like uh the throughput of the system, the resource usage, the error rates. Uh so it doesn't like of course we don't like errors, but um a like a healthy system can also produce errors. So uh you have to have uh like uh certain assumptions on this. So one thing is that uh you have to define what is acceptable yourselves, okay? So if we were designing the uh like the system for, I don't know, Uber or uh like Trendyol or something, of course uh from the product owners we would get very strict, very detailed analysis. So a request like uh should never be responded uh like uh like uh like exceeding this number, uh the average should be that, so on, so forth. But we don't have this here. So uh you have to put this yourselves and then uh do the performance evaluation, okay? But you should you should have this. So um you should uh especially for the latency and error rates, uh you should have uh like uh the metrics yourself, okay? Now, from the resource usage, uh the cloud service providers provide their own monitoring uh dashboards, okay? Uh very nice, maybe you have seen it in the in-class practice. Uh like each of them have this service. So um AWS, like what was the name, uh CloudWatch or something like that, okay? Uh but you have the similar thing in Google as well, and it will give you uh like give a performance uh graph of uh like CPU of that of that VM versus time or something. But there is something you have to be careful about: these are coming with a delay, okay? So if something crashes or like uh things go not that well, uh there's gonna be a delay for you to see, okay? Um it might be difficult for you to export the CSV for this um and then um redraw yourself. I mean, you can do it, if you can do it uh that would be nice, but uh I will accept these screenshots uh from the uh Google's own monitoring system uh to put in your report, okay? Great. Uh so about the performance uh graphs that you should be drawing, okay, there are so this is this is a special type of performance graph, okay? What is special about this? What do we have in the x-axis?

Speaker 3: Time.

Speaker 1: Time. So we observe how the system evolves over time, okay? But uh there is a more important uh performance graph which I will be expecting from you, and uh this will not be readily given by uh the cloud service provider, is about uh when you change the system parameters uh yourself, what I mean let's assume that that's latency that we are looking at, what's the average latency and for which case? Uh let me uh further clarify what I mean, okay? Let's assume that you think that uh there are multiple VMs, okay? Uh I mean that not you think, there are multiple VMs in your system, and let's assume that they all have the same uh virtual CPU and memory, and and this is of course these will be our parameters, okay? And uh let's assume that um you do the you do the experiment like uh 1 gigabyte RAM, um I don't know, 2, 4, 8, 16, so this is kind of like a logarithmic uh graph, okay? And then uh and of course VMs are not the single thing, there are a lot of things going on here, and you do Locust and uh get the average latency, okay? So uh you can um say that like uh I don't know, the latency of course here will be more. If you get something like that, then this is a clear explanation uh of of how the system uh resources for this case affect the overall system, okay? Not necessarily you will get uh such a clear thing, okay? Maybe this can also be the case. What would that mean?

Speaker 3: Over-provisioning?

Speaker 1: Uh maybe over-provisioning, or maybe uh that VM capacity uh selection is not critical uh within these ranges for your system. Maybe the bottleneck is somewhere, maybe the latency is too high, okay, not because there's a problem with this VM. Maybe these VMs uh don't have too much to do, even like a small amount of RAM would do that, but when you go here, maybe there is a database locking the system and there maybe you didn't play with the resources. So it can either be uh over-provisioning or maybe this might be uh this might not be the solution of the high latency, okay? So uh so these don't have uh like uh question like uh straight answers, so you have to play with the system uh like a detective and uh try to understand what's going on here. And in your uh report, uh so like are we all on the same page about this type of graph? This doesn't mean like the latency can be another metric and uh what we vary can be something else, okay? So this can be the number of VMs. But what we have here is that here we have a time-dependent result, and here a single point is something that summarizes all this behavior, okay? And one other thing is that sometimes we want to play with two things, okay? For instance, for the VM case, RAM is something, but also the number of cores could be uh important. So let's assume that this one have one uh CPU cores, okay? So that point shows uh when we have VMs with one CPU core and 8 gigabyte of RAM. And let's see the effect of the number of CPUs, so you do another uh like uh experiment and it can be something like that. Latency should be lower, of course. Okay. So this is like the uh black 1 vCPU, red 2 vCPU, okay? This is of course hypothetical, and unfortunately when you do the real experiments, uh not always uh the the uh results will be that clear, so it it will require your further investigation, okay? But uh so to go back, in your report, in your project, uh you find a software, you design the cloud architecture, okay? And in this architecture you find all the parameters that can be played with. You initially play with like uh like uh like a playground, you can do a lot of things yourselves, and then you understand what matters most, and then you show the effect, okay? And then uh for instance, uh if you have a latency threshold, okay, you can say that this VM should either uh have this or this uh or that configuration, okay? So these are the insights that you would get from the system, and that's also something important uh for the project, okay? So you say, I understand my system, I understand my parameters, I play with them, I I do the uh results and I can interpret interpret them, okay? Uh I can find the uh performance bottlenecks, okay? And of course, uh one other thing is that uh cost is also important, okay? Uh uh make sure that you stay within the uh this 300 uh trial, okay? And you have to show this in your report as well. So um because that requirement is also present in the daily lives of the cloud engineers, okay? You cannot take infinite amount of money and resources and do it, okay? So you have to discuss the cost as well and show that like the cost fits into this. And uh remember that you have to do a lot of um experiments when you put the Locust on. So of course like multiple instances, maybe in your system uh the VMs will dynamically pop up, so there's gonna be vertical scaling, uh horizontal scaling, so on, so forth. So the tests may cost a lot uh depending on your case. So uh that's also something you should be aware of, maybe redesign your architecture, so on, so forth. Are we all on the same page? Do you have questions? Okay, um right. Okay. Okay, so the GitHub becomes very important, okay? Uh uh it should have the source code of the application, uh your code for uh cloud, cloud test scripts, also something forgotten here, uh the results, okay? Uh so it should be uh repeatable uh in the case. You will have a uh demo video. It should be short, two minutes is okay. Uh generally what I expect in this video is like uh you go over the dashboard, you run the system, you see the performance, and you explain it, uh so on, so forth, okay? So one important thing is that you will uh learn a lot from the system, uh from this term project. And maybe in the last one or two years this might have become more easy with AI, but still that's an important issue, okay? So uh there is a Kubernetes cluster, there is a pod that is there is a load balancer, uh there is a like multiple UI pods, there is microservices, some of these microservices go to uh DB, uh some of these uh microservices need another service that you create on your VM, uh maybe another load balancer here and multiple VMs, uh and this will go to a serverless function, this one, so on, so forth. Okay. Now, I very easily draw them like this, okay? But it will take uh a considerable time of yours to these connections, okay? Because um like in the dashboard you can create VM, you can create a Kubernetes cluster, but in a pod, to make a pod be able to talk to a database, to for a pod to be able to talk to another VM, so on, so forth, there has to be a lot of configurations, assumptions, so on, so forth that needs to be taken, okay? So if I were you, okay, uh I would parallelize the tasks for this term project, okay? So one task is find software, okay? But while doing that, if you want to get your hands dirty, you can really try things like like if there is a Kubernetes cluster, how can a pod talk to an outside VM, okay? Just like put a silly pod here, a silly VM here, just make them talk to each other. How can a pod here can talk to a serverless function? How can a serverless function do that, so on, so forth. So these are really uh very useful exercises, and uh if you get your hands dirty with that, it would be very easy once you uh like uh design your own cloud, okay? So once you finish this course, okay, and this term project, if I ask you to do it again, it would be like hopefully very like much easier for you, okay? So this is the part that you learn. Any questions? Seems like we don't have. So let's have a short break, then—ah, yeah, please.

Speaker 4: Just is it individually or in groups?

Speaker 1: Um yeah, uh that's a good question. Uh so depending on the size, do you have a preference?

Speaker 4: Groups.

Speaker 1: Like everybody prefers groups. So sometimes some students prefer to work alone. Uh and of course there is this uh like I don't know how many students we are we are, uh maybe we are not divisible by two, I think we are 19. So somebody should work then alone. If you all accept these like terms, then uh you can do it uh in projects, okay? But if somebody comes to me and I'm alone, then you're all gonna be alone.

Speaker 5: I can work alone.

Speaker 1: Okay.

Speaker 6: I can work alone as well.

Speaker 1: Okay, but then still we are not divisible by two. Okay. Great, let's have a break, then uh I'll also give some further mechanisms, you will like uh have a like uh initial phase, uh but let's talk after the break.

Speaker 4: Thanks.

[inaudible]

Speaker 1: Okay, couple of last words about the term project. It will have a Phase 1. We shall we will now decide on this Phase 1. It's gonna be something very simple, okay? Your partner's name, or whether you are alone, okay? Uh uh where your application code resides. So not only you will say we will do this, but you will show me the application code, okay? And you will have a tentative cloud architecture. Tentative means at the end of the semester the cloud architecture may of course change, okay, while while you started designing it, implementing it, debugging it, okay? But from from now, what you see as this diagram and explanation, your so trying to create this cloud architecture will also give you some insight. And last but not least, the cost estimation. So for cost estimation, how can you estimate the cost? You can say that uh we will use Kubernetes, and uh Kubernetes in managed mode is priced like this, and when we like increase the uh load with Locust, we expect uh this much uh usage uh will be done uh per experiment, and we will do 10 such experiments, so on, so forth, okay? So this is just an estimate. So in your final report, uh if your estimate is not uh correct and uh if it turns out that you need to change the cloud architecture a lot, this is not gonna be a problem, but you you need to have those uh but not random things, so things that you really think uh that would be the case, okay? So let's decide on a deadline for this, okay? Uh so today is 9th, okay? Uh how about 15th, Sunday? Too early?

Speaker 2: Too early.

Speaker 1: Too early. What then?

Speaker 4: One week later.

Speaker 7: [inaudible]

Speaker 1: One week later. So 22, you say.

Speaker 4: Deal.

Speaker 1: Sorry?

Speaker 4: Deal.

Speaker 1: I haven't I will say whether it's a deal or not. I'm just getting uh the answers, okay? Okay. So uh in order to like decide, we need to have maybe more information. Okay, uh right. So if we do 22, you will have just two more weeks and this is gonna be the presentation week. So I don't think 22, like like you will have just two weeks for this, okay? So we are here now. Um so maybe we can put something in between. So this week you will present in class, okay? Right.

Speaker 2: In 16th of November week?

Speaker 1: Sorry?

Speaker 2: In uh 9th week, do you say? 16 November?

Speaker 1: So we are here now, right now, okay? If we say 15, we give you one week for that, okay? So independent of how many uh like weeks we give, so you will you have uh one week, two week, three weeks, four weeks, so you have a month uh to all of to all of it, okay? Uh so in this four weeks, I think uh this is uh much better, okay? Uh plus two. I mean, I'm okay with that, okay? I'm okay with anything, but uh like uh it will give you more uh like uh encouragement uh if you do it that way, okay? So this is just uh an interim report, okay? This is just to make sure that you are on the right track, okay? Uh this is based on the fact that we all all of us uh work with deadlines, uh fortunately or unfortunately, I don't know about that, okay? Deal?

Speaker 4: Deal.

Speaker 1: Okay, thank you.

Speaker 2: Can I ask a question regarding the project? Uh the specification document uh was saying that we should deploy it uh on cloud uh when we uh submit the project, so it should be deployed on the product...

Speaker 1: Yes.

Speaker 2: ...uh on the cloud. Uh should we expose any public uh endpoint and you will you access it through that endpoint when you are testing our submission?

Speaker 1: Okay.

Speaker 2: Because uh since this is a very complicated and expensive uh architecture, uh sometimes uh there are external uh attacks on our public endpoints and it may increase the cost. So I was thinking that maybe we should limit it to uh to some IP addresses, for example I will only allow me to access it on firewall.

Speaker 1: Okay, okay. That's also a very good question. Uh both security and keeping these things up uh even like uh without like uh further uh putting load on them may cost you. Therefore, generally uh while we reach the grading uh period, uh we get contact uh with all uh groups and they say, uh now our code is in hibernate mode, whenever you say uh we will like uh turn it on again, for instance, okay? But on GitHub, I will have all the necessary things to do. So I don't use AI for uh reading your midterms. Of course, I will take advantage of uh AI uh to, hmm, uh do this experiment like this and show me what it's doing, so kind of thing. So uh so please make sure that everything is in repeatable form.

Speaker 2: So will you run load tests on our endpoint?

Speaker 1: I don't know, like if my tokens, like if I if I have the money, maybe I'll do it, right? Let's see. But the important thing is that you have to keep your uh GitHub tidy, whether me or AI, uh like uh I should like uh be able to go over, see the data, maybe I will not run the thing again, maybe just go over the data, uh go over the code, so on, so forth, okay? And another thing, there is a bonus uh like uh if you use Terraform. Uh and uh what was Terraform? Terraform was an infrastructure as code um framework where you don't do anything from the UI, but you write the code and when you say terraform apply, like uh the uh like Google uh creates that, okay? I don't like uh please don't start Terraform from the beginning, so I mean uh that's my advice, you can do whatever you like. While working with AI, uh like uh their Codex might say that like uh, oh, let's do it from like anyway it's a bonus, let's do it uh from the beginning. So uh please like uh go through this like uh like uh use AI not here, but in all of your tasks very wisely. Please make sure that you are in the steering wheel, okay? Of course, if you give this, like uh after uh six minutes it will give you something uh probably working, okay? But uh this is not what we're trying to achieve here, okay? And also I will try to uh ask questions in the uh final exam uh to test whether uh like uh you really understand uh your topics, so on, so forth. And that answer that you give in the uh exam might be a multiplier uh for your term project uh like uh grade. Multiplier, like it can be zero as well.

Speaker 2: Can it be bigger than one?

Speaker 1: Maybe if I like it too much, why why not, okay? Anyway, I mean this is not a grading game, okay? Uh this is just to like I'm trying to encourage you to really understand the content. Uh it's a difficult thing to do in this AI age, uh uh but that's what we can what I can hope for, okay? So uh you will do you will do the presentation, so presentation will allow me to ask you questions whether uh Codex or you did it, or uh you made Codex do it, we will we will see, okay? Uh so please uh get prepared for the uh in-class presentation. And during the presentation, both of the students should divide the presentation and like uh each of them uh answer, and they have to be able to answer, I can ask any of you, okay? Please don't say he was doing the backend, she was doing the frontend, no, okay? You you should like uh like you should know what you submit, okay? Great. Uh right, so yes?

Speaker 5: Can I ask something? Did we decide who will work solo?

Speaker 1: No, uh you will decide. Uh so...

Speaker 4: Like there is he's gonna put up the Moodle thing, you need to write who's your partner or working solo.

Speaker 5: Okay, okay.

Speaker 1: Okay. So, but uh like you have to like decide for yourself, okay? If divisible by two, then I'm okay with uh like the solution.

Speaker 8: Can we use Pulumi as infrastructure as a code instead of Terraform?

Speaker 1: Sorry?

Speaker 8: Can we use Pulumi instead of Terraform?

Speaker 1: Uh uh why do you want to use Pulumi?

Speaker 8: Uh I think syntax is uh more readable and understandable because uh we can write it as a Python or Java code.

Speaker 1: Okay, let me double-check that. Probably I will say yes, but uh let me uh let me know what I'm saying yes to, okay? I'll double-check. Okay. So uh remember we were discussing the load balancing thing and uh this also uh showed up uh in the uh midterm exam as well. We have also talked about the HTTP redirection. Uh remember HTTP redirection was not originally something uh invented for load balancing. However, uh we can make use of this mechanism to do actual load balancing, okay? Now let's come to uh real uh load balancing stuff, okay? So I'm not sure, so things are changing fast, I'm not sure if still uh physical load balancers uh are being uh like uh sold uh on the market. I suspect they they should be, but I'm not super sure, okay? So in your uh cloud system, these are dedicated hardware uh just for load balancing uh like uh the incoming traffic. And they should be extremely efficient because the delay that you're experiencing here is uh contributing to the overall delay that the end user is experiencing. So why are why are we doing load balancing in the first place? We are doing because if we don't do it, then the VM, container, whatever becomes uh like loaded too much, then the delay increases, okay? In order to decrease that delay, if we put something that distributes the load and introducing a lot of delay itself, then that would be meaningless. Therefore, these are really very high-throughput uh devices. Um normally when we use uh Google, AWS, or something, they have load balancers themselves, but they are more like load balancer as a service type thing. So we sometimes don't know if they're using like physical load balancers or just putting a high-capacity VM and putting load balancing uh software on top of that. Uh they're not uh like uh super uh transparent on this, okay? Now, what what one thing is important, whether you use something like that or you use uh Google's load balancer, is the differentiation between uh Layer 4 and Layer 7. Remember we we have discussed this uh in the networking review. Uh what was Layer 4?

Speaker 2: Uh transport layer.

Speaker 1: Transport layer. And normally we don't have seven layers, normally we have five layers and the fifth layer is the application layer. But due to historical reasons, OSI, the European thing, used to have uh Layer 7 as the application. Therefore, uh this means the application layer, okay? So that means we can do the load balancing on the transport by just looking at the transport layer's information, meaning uh like TCP or UDP, or we can look at the application, then it becomes uh more uh difficult because application has its own protocol and the um load balancer need to understand that protocol to look where uh in that. So I will in the coming slides give examples to that, uh hope uh this this will clarify.

Speaker 2: Can I ask a question regarding this uh table? Uh it says 20,000 transaction per second uh for ALB-X E5, but uh 400,000 requests per second. So does it mean if 20,000 individual uh user tries to establish a connection, it it does it...

Speaker 1: Where is 20—is this?

Speaker 2: Yes.

Speaker 1: This one, okay. So this is transactions per second, not necessarily from a like a user may transmit a lot of transactions as well. So this is not about whether it's coming from a single user or—of course, generally coming from multiple users, a single user wouldn't create such traffic. But this doesn't mean that there are like uh like uh 20,000 individual users uh just contributing one transactions per second.

Speaker 2: Uh I mean, what I didn't understand is uh why those two numbers are so different.

Speaker 1: Ah, okay. That's uh good, because uh their capacity is different. So this is uh a much more capable one, okay?

Speaker 2: So the second one assumes that uh it will have uh more requests in a single SSL transaction?

Speaker 1: Actually, uh not assumes, but it has the capacity uh to process uh more uh transactions per second because this is a computer at the end of the day, and this one is a more powerful computer, that's the difference. And we can understand about here, so the uh memory sizes.

Speaker 2: Uh like that I guess I couldn't ask properly. Uh does the second machine load balancer uh able is it able to uh handle 400,000 individual requests, or if those all 400,000 requests come from different machines, it cannot handle it because it cannot establish more than 20,000 SSL connections at the same time?

Speaker 1: Hmm, okay. Um so this table does not give uh information about the connections that it can do. Here, SSL transactions uh means, you know, uh this is HTTP, this is kind of like HTTPS. So that security uh like brings a computational overhead, so therefore these two numbers are different when you compare from this one. So I think the more important thing to ask is not from here to here, but why this differs from here to here.

Speaker 2: Yes, my question was already that.

Speaker 1: Okay. So this is about um the SSL's own uh like uh deciphering mechanism uh contributing to extra computational uh requirement.

Speaker 2: Okay, so if I'm going to serve a public website, I care with SSL transaction per second, not the...

Speaker 1: Exactly, exactly. So this is kind of like a not super new slide. Uh so as I said, I'm not sure like uh such a brand like exists, uh like do they still sell physical load balancers? And even if they did, of course uh the like uh the numbers that we see here would be a lot different, okay? Okay. Uh great. Now, uh what does a Layer 4 balancer mean? So is this a Layer 4 or Layer 7 balancer? Sometimes uh we can configure it to be an L4, sometimes L7, but this is an important um distinction because we will have this distinction in cloud-based load balancers as well. So if you look at the uh documentation of uh Google, you will see that uh there are L4 balancers and L7 balancers, so on, so forth, okay? Now, the difference is like so there's a load balancer here, and the load balancer typically, if it's not an internal load balancer—sometimes we have internal load balancers—but if this is not an internal load balancer, then this is the one that is like uh receiving the end user's traffic, okay? Now, um and it will a load balancer does not necessarily need to serve VMs, but this is one of the uh most typical cases, therefore I will try to explain with this in mind, okay? So VM 1, VM 2, VM 3, let's assume that this is the case. So there's an outcoming like uh traffic coming from out, and the load balancer distributes this to three VMs, okay? Now, um Layer 4 means uh like the TCP, okay, or UDP, okay? And if we are uh looking at this only, okay, uh we can only see the port number here, okay? And port number uh would only tell us about uh which application is this, but will not give you further information, okay? And if we see, let's for the sake of simplicity, we see 80 there, and if these are all web servers, web server 1, uh web server 2, web server 3, then uh the load balancer would know that, hmm, this what I received is a is web and I have already three web servers, uh let me distribute this among these three web servers. But if you're into web uh programming, you know that once you enter inside the web, so you go to uh HTTP, uh there are many other things going on. So an HTTP request may be just a control messaging, it may request an image, it it may try to, I don't know, uh download a video, like there can many things can be happening, okay? But if we are looking from the perspective of Layer 4, Layer 4 just understands what application is that and is not allowed to look into the uh internals. Therefore, here uh like the most common thing that you can do is to apply round-robin, okay? Round-robin means uh like a request comes, you send it to this one, the next one to this one, next one to this one, so on, so forth, okay? Or you can do more intelligent things. Um so round-robin, uh like remember we can do like not super nice, but we can do with DNS, okay? But here there are things like weighted round-robin, which means uh if this has capacity of this one is 10, if capacity of this one is 5, if capacity of this one is also 5, okay? Like I just made up these numbers, so this capacity is a like uh combined metric showing like number of CPUs, RAM, uh so on, so forth, okay? Then this means like you send here two requests, then one, one, two, one, one, kind of like this. So weighted means you look at uh certain uh things and you uh weight them. You can also do like least connection, weighted least connection, there are others as well. But what is important here is that Layer 4 does not go inside the uh application itself. Therefore, if we go if we follow the uh web uh example, okay, uh while we're trying to load balance, we're we don't know if this is we are now sending JavaScript or PHP, uh is it now downloading an image, so on, so forth, we are not aware of those, okay? So identical functionality is assumed here, okay? Now, if you do uh Layer 7, then uh Layer 7 would look into the application, okay? This doesn't necessarily have to be web, this is just an example we're following in the slides. Uh then depending on uh what type, what subprocess, what subservice that we are attending to, then um if we are using Layer 7, then the these servers also become uh different. So let's give an example of what we're uh maybe mentioning here, okay? Uh Okay, so this is inside the data center. Uh so this can be, as we said, this can be web server 1, web server 2, web server 3, uh 5, or like uh 4, 5, 6, uh so on, so forth, okay? Uh so if we have a uh Layer 4, we just like distribute it. However, uh this might be the case where we don't have just web servers, but maybe uh just files from somewhere, images from somewhere, JavaScript engine somewhere, this somewhere, that somewhere. So we um understand the architecture and put dedicated servers for uh subprocesses. So this is in practice uh this in practice coincides with the microservice uh paradigm, where you don't have a monolithic application, but uh there are uh different parts responsible for different things, but these are not like application by themselves uh like visible from outside, uh but they're just we just decompose it into subservices, okay? So here, if we if we have such a uh configuration, then this uh load balancer should be a load balancer of type 7. Uh it should be something more powerful because uh like like looking inside the fields uh while uh while it's traveling on the wire uh is um becomes more complicated when you include the application itself, okay.

Speaker 2: Can we say this becomes uh more like an API gateway rather than a load balancer?

Speaker 1: Uh that's a good question. Uh not necessarily, okay? Yeah, you are right, so this can be an API gateway kind of thing, uh but uh maybe in other configurations it's not. So uh when I put it like this, it gives us the like impression that it's kind of like uh different things uh flowing to different places, but in API, uh the request itself uh gives uh the API uh like um the endpoint, okay? Uh so maybe it's like I can even answer like no, this is not an API gateway, because here the user explicitly says what it wants, okay? Here, user is not aware that we have these microservices. It it says like HTTP, I want like—it just goes on with what it tries to do. Here, the load balancer looks at the internals and finds the one that is really responsible for that, okay?

Speaker 2: But then uh if then it's not looking into request fields to decide which uh application will it forward...

Speaker 9: User is already requesting what it wants, like...

Speaker 1: Exactly. Uh so it's the duty of the load balancer to go and look inside. So let's let's see an example of that, maybe that will be more helpful. Uh Okay, so here that's an example of Layer 4 uh web balancing, whereas here uh we have, I don't know, um assuming that this is a it has a blog uh backend and the other backend, here just by looking inside you decide which server to send it to, not like API. So this is not we're not having an API call here. So you can um redesign the system such that like uh here what we see as load balancer, uh we put another component here and uh the backend can be accessed through API. So this is another design, that could that can be done.

Speaker 2: So if you wanted to say it was an API gateway, it should uh be fetching other uh necessary data which it decides on its own, right?

Speaker 1: Uh if it was an API, no, uh because when in your request you already say everything that is uh necessary to fulfill this API. So it's generally like in the API it's our duty, okay? Here in load balancer uh 7, it looks inside and decides where to send. Yes, please.

Speaker 9: So if I have homogeneous servers and uh for balancing the load I need to be checking some sort of a state variable on the VMs instead of looking at the request, like what would I need to do? I'm I don't want to use like round-robin, I want to look at uh some state variables on each of the VMs and then have an application to decide which VM to send.

Speaker 1: Okay, what kind of state, for instance?

Speaker 9: Like uh maybe CPU utilization.

Speaker 1: Okay, great. You can do that as well. So this is kind of like a more advanced version of that, where uh then uh you have some monitoring info coming to your uh load balancer and you make the like arrange the weights dynamically depending on those CPU utilization. That can be done, uh but it should not be uh based on the instantaneous CPU utilization because instantaneous CPU utilization is so fluctuating. So you should have a weighted average, uh like a time uh time-window-based average, but you can do that as well.

Speaker 9: Then I would have to communicate from my VM to the load balancer just for this?

Speaker 1: Uh yes, and uh there is there is even more communication going on here. So if you really create a load balancer like that, okay, um you don't need to use uh like a physical load balancer, so there are load balancers very well known like HAProxy, where you can take a VM and install HAProxy on it and it becomes a load balancer. And if you do that, you have to put like uh give the IP numbers of this to this uh load balancer. Also, uh Google uh GCP allows you to create something called uh, I don't know, VM template or something like that. So the load balancer, you can say that um minimum 3, maximum 10 instances I want, okay? And you give the um rules for uh like uh going up and down, okay? And then this will be automatically done by Google for you. So depending on the utilization, new VMs will be entered to the system. So when a new VM entered, internally this IP should be known by the load balancer, and we don't do that uh if you use this automatic load balancing service. But in reality, uh like this load balancer should at least be aware of the IP addresses of these systems, but depending on how advanced the case is, uh like there might be more info flowing into load balancer, if if load balancer supports that, okay? Okay. Another question here maybe you can ask uh would be like if you're using round-robin and Layer 4, uh then we are automatically assuming that this what we're trying to serve is stateless, okay? Uh but this is not always the case, even for VMs, okay? So we do a login, okay, and do something, okay? Although these are all the web web application, uh identical web applications, um so the state, how handling the state should become uh can become uh really tricky. If you are not using the state here, put all the state into database, then these become stateless and you can use round-robin for uh Layer 4 uh as you like. But uh keeping the state in the database and like going to database for that sometimes uh like uh induces a lot of overhead, uh and we may want to keep the state here, then the load balancer should be aware uh of uh a request coming from a certain IP uh and a link to to the uh one of the existing servers. So there are things called sticky sessions, sticky session or session affinity, these are the terms. And uh also within Kubernetes uh there is a load balancer, and the load balancer also allows for that. Uh so for sticky session, uh you somehow like use cookies or similar mechanisms to make sure that the load balancer, uh even if it does round-robin or something, uh makes sure that um the same connection with the end user goes to the same one always. If if it's stateless, then there's no problem, okay? So one important thing, so this is the HAProxy, like you can uh like if you want uh put it on a VM and uh create a load balancer and put extra VMs, show them, this is all uh things that are doable. One important thing is that why should we, I mean when should we do Layer 4 or Layer 7? I mean, definitely Layer 7 is more uh complicated, right? Why it's more complicated? We need uh more processing power here, we have to be aware of the internals of the uh application, so on, so forth. I mean, it needs it has to have an advantage, otherwise like uh nobody would do Layer 7 uh applications. So what are the possible advantages that we can get uh from um like using Layer 7?

Speaker 2: Uh when we use uh Layer 7, uh as you explained earlier, we are actually just routing the uh request to required uh server. Like it's not actually load balancing the load into several virtual machines, it's just like if it's /image, it's just routing it to a virtual machine, and et cetera. So uh I still don't see it as a load balancer, it's just like a router to me.

Speaker 1: Ah, okay. Uh but uh here uh like that's that's good, so there can be more than this. So this can be also scaled up and down. So this one, depending on the load, if there is too much load on this, then we can create another one, and the load balancer would know.

Speaker 2: So a Layer 7 load balancer is actually Layer 4 load balancer with routing capability, right?

Speaker 1: Uh no, because like there is nothing like Layer 4 here, but uh like uh here what like if this thing is static, then this is static. But generally we have horizontal scaling here, therefore the number of VMs, pods dynamically increases or decreases, and the load balancer knows about them. And the uh what you're trying to say is that there can be uh like a further uh scaling for each of the microservices here. Yes. So uh one thing is that here, not necessarily we have six, so we have a VM, okay, just one, okay? And let's assume that if CPU utilization goes over the 70%, then create another one, we created another one, okay? So here we create the whole application as a bulk, okay? But creating an application as a bulk, okay, uh introduces a lot of things. So this VM, uh this monolithic application can have three subparts, and the reason why the CPU utilization is so high, maybe just this one is responsible for that. But when we replicate it, of course we need to replicate everything, and even if they're not like uh super busy, uh just like making them up and running also requires some uh computational uh overhead, okay? Therefore, there is a uh uh if the application is already composed of uh internals, uh replicating them as a whole might introduce uh like a higher uh computational use. Not always, this depends on the um this depends on the internals as well. Therefore, uh the story is that this uh like um with the microservices paradigm, we already started seeing these uh subservices, uh like uh microservices, uh then it's more efficient to scale up and down individual uh subsets of these applications instead of like like uh like creating uh one more. But these are not very uh like um like uh very easy things, because remember I I sent uh you a YouTube video of of that you have sent. In that video it was discussing that just like exactly this, and then uh like giving the example that like therefore like uh monolithic one um had superior like uh like cloud usage. Because that also depends on uh what your application really is. So like in this world and in technology world in general, like uh like we shouldn't be like too much carried away with the hypes and like uh like uh certain trends, uh but we have to know what we are doing. So when we compare Layer 4 and Layer 7, uh here uh for Layer 4 we have to create the whole set again. But if this is just something doing something, just one thing, then maybe it's not too bad to create it uh as a whole. Are we all on the same page? Great. So 17 is the interim deadline, right? Okay. See you then.```
# KOD: server.py
```
     1	import os
     2	import json
     3	import urllib
     4	import logging
     5	import asyncio
     6	
     7	from flask import Flask, render_template, send_from_directory, request, redirect
     8	from flask import session as flasksession
     9	from flask.debughelpers import attach_enctype_error_multidict
    10	from bundle import ASSETS_DIR, STUB_DIR, TEMPLATES_DIR, BASE_DIR, CACHE_DIR, LOGS_DIR
    11	
    12	app = Flask(__name__, template_folder=TEMPLATES_DIR)
    13	
    14	# SILENCE FLASK BUT NOT SERVER LOGGER
    15	logging.getLogger('werkzeug').disabled = True        # False enables flask logging
    16	
    17	log = logging.getLogger(__name__)
    18	log.setLevel(logging.INFO)
    19	log.propagate = False
    20	
    21	def _logging_filename():
    22		if not os.path.exists(LOGS_DIR):
    23			os.mkdir(LOGS_DIR)
    24	
    25		from datetime import datetime
    26		ts = datetime.utcnow().strftime("%Y-%m-%d %H %M %S")
    27		return f"{LOGS_DIR}/{ts}.log"
    28	
    29	def _logging_setup(handle):
    30		handle.setLevel(logging.INFO)
    31		handle.setFormatter(logging.Formatter('[%(asctime)s] %(levelname)s %(message)s', "%Y-%m-%d %H:%M:%S"))
    32		log.addHandler(handle)
    33	
    34	_logging_setup(logging.StreamHandler())
    35	
    36	log.info(" [+] Loading basics...")
    37	
    38	if os.name == 'nt':
    39		os.system("color")
    40		os.system("title Social Empires Server")
    41	else:
    42		import sys
    43		sys.stdout.write("\x1b]2;Social Empires Server\x07")
    44	
    45	# load server config -------------------------------------------------------------------------------------------
    46	from server_config import get_server_config
    47	
    48	host = get_server_config()["server"]["ip"]
    49	port = get_server_config()["server"]["port"]
    50	if get_server_config()["server"]["write_logs"]:
    51		_logging_setup(logging.FileHandler(_logging_filename(), mode='a'))
    52	
    53	# --------------------------------------------------------------------------------------------------------------
    54	
    55	log.info(" [+] Loading game config...")
    56	from get_game_config import get_game_config, config_refresh
    57	
    58	log.info(" [+] Loading players...")
    59	from get_player_info import *
    60	from sessions import *
    61	load_saved_villages()
    62	
    63	log.info(" [+] Loading server...")
    64	
    65	from command import command, CMD_STATUS_OK, CMD_STATUS_NOT_IMPLEMENTED, CMD_STATUS_FAIL, CMD_STATUS_ERROR
    66	from engine import timestamp_now, get_default_town_id
    67	from version import version_name, quest_ids, survival_arenas
    68	from constants import Constant
    69	from server_hmac import construct_hash_and_payload, check_hmac
    70	from avatars import get_avatars
    71	
    72	log.info(" [+] Configuring server routes...")
    73	
    74	##########
    75	# ROUTES #
    76	##########
    77	
    78	## PAGES AND RESOURCES
    79	
    80	def do_logout():
    81		# Log out previous session
    82		flasksession.pop('USERID', default=None)
    83		flasksession.pop('GAMEVERSION', default=None)
    84		flasksession.pop('RUNNER', default=None)
    85		flasksession.pop('TOWNID', default=None)
    86		flasksession.pop('CMDERR', default=None)
    87	
    88	@app.route("/", methods=['GET', 'POST'])
    89	async def login():
    90		do_logout()
    91	
    92		# Reload saves. Allows saves modification without server reset
    93		if get_server_config()["server"]["allow_save_reloading"]:
    94			reload_saves()
    95		# If logging in, set session USERID, and go to play
    96		if request.method == 'POST':
    97			flasksession['USERID'] = request.form['USERID']
    98			flasksession['GAMEVERSION'] = request.form['GAMEVERSION']
    99			flasksession['RUNNER'] = request.form['RUNNER']
   100	
   101			uid = request.form['USERID']
   102			version = request.form['GAMEVERSION']
   103			runner = request.form['RUNNER']
   104			log.info(f"[LOGIN] USERID={uid}, GAMEVERSION={version}, RUNNER={runner}")
   105	
   106			if flasksession['RUNNER'] == "RUFFLE":
   107				return redirect("/play/ruffle")
   108			elif flasksession['RUNNER'] == "FLASH":
   109				return redirect("/play")
   110			else:
   111				return redirect("/play")
   112		# Login page
   113		if request.method == 'GET':
   114			saves_info = all_saves_info()
   115			return render_template("login.html", saves_info=saves_info, version=version_name)
   116	
   117	@app.route("/reg", methods=['GET', 'POST'])
   118	async def new_player():
   119		do_logout()
   120		return render_template("new_empire.html", version=version_name, avatars=get_avatars())
   121	
   122	@app.route("/reg/new", methods=['POST'])
   123	async def new_player_register():
   124		do_logout()
   125	
   126		#log.info("request: "+json.dumps(request.values, indent='\t'))
   127	
   128		result = check_player_name(request.values["playername"])
   129		if not result["ok"]:
   130			# TODO: show msg to user
   131			#log.info(result["msg"])
   132			return redirect("/reg")
   133	
   134		playername = request.values["playername"].strip()
   135		# skiptutorial = 0
   136		# if "skiptutorial" in request.values:
   137		# 	skiptutorial = request.values["skiptutorial"] == "skiptutorial"
   138		# starting_draggy = request.values["STARTING_DRAGGY"]
   139		avatar = request.values["AVATAR"]
   140	
   141		flasksession['GAMEVERSION'] = request.form['GAMEVERSION']
   142		flasksession['RUNNER'] = request.form['RUNNER']
   143	
   144		if "0926" not in flasksession['GAMEVERSION']:
   145			skiptutorial = 1
   146	
   147		# flasksession['USERID'] = new_village(playername, skiptutorial, starting_draggy, avatar)
   148		flasksession['USERID'] = new_village(playername, False, None, avatar)
   149	
   150		if flasksession['RUNNER'] == "RUFFLE":
   151			return redirect("/play/ruffle")
   152		elif flasksession['RUNNER'] == "FLASH":
   153			return redirect("/play")
   154	
   155		return redirect("/play")
   156	
   157	# old redirects
   158	@app.route("/new.html")
   159	async def new_redirect():
   160		return redirect("/new")
   161	
   162	@app.route("/ruffle.html")
   163	async def ruffle_redirect():
   164		return redirect("/play/ruffle")
   165	
   166	@app.route("/play.html")
   167	async def play_redirect():
   168		return redirect("/play")
   169	
   170	@app.route("/play")
   171	async def play():
   172		log.info(flasksession)
   173	
   174		if 'USERID' not in flasksession:
   175			return redirect("/")
   176		if 'GAMEVERSION' not in flasksession:
   177			return redirect("/")
   178	
   179		if flasksession['USERID'] not in all_saves_userid():
   180			return redirect("/")
   181	    
   182		USERID = flasksession['USERID']
   183		GAMEVERSION = flasksession['GAMEVERSION']
   184		log.info(f"[PLAY] USERID={USERID}, GAMEVERSION={GAMEVERSION}")
   185	
   186		return render_template("play.html", save_info=save_info(USERID, True), serverTime=timestamp_now(), friendsInfo=fb_friends_str(USERID), version=version_name, GAMEVERSION=GAMEVERSION, SERVERIP=host, PORT=port, offers=get_version_settings(GAMEVERSION)["show_offers"])
   187	
   188	@app.route("/play/ruffle")
   189	async def ruffle():
   190		log.info(flasksession)
   191	
   192		if 'USERID' not in flasksession:
   193			return redirect("/")
   194		if 'GAMEVERSION' not in flasksession:
   195			return redirect("/")
   196	
   197		if flasksession['USERID'] not in all_saves_userid():
   198			return redirect("/")
   199	    
   200		USERID = flasksession['USERID']
   201		GAMEVERSION = flasksession['GAMEVERSION']
   202		
   203		log.info(f"[RUFFLE] USERID={USERID}, GAMEVERSION={GAMEVERSION}")
   204	
   205		return render_template("ruffle.html", save_info=save_info(USERID, True), serverTime=timestamp_now(), friendsInfo=fb_friends_str(USERID), version=version_name, GAMEVERSION=GAMEVERSION, SERVERIP=host, PORT=port, offers=get_version_settings(GAMEVERSION)["show_offers"])
   206	
   207	
   208	@app.route("/new")
   209	async def new():
   210		return redirect("/")
   211		#flasksession['USERID'] = new_village()
   212		#flasksession['GAMEVERSION'] = "SocialEmpires0926bsec.swf"
   213		#flasksession['RUNNER'] = "FLASH"
   214		#return redirect("play")
   215	
   216	@app.route("/crossdomain.xml")
   217	async def crossdomain():
   218		return send_from_directory(STUB_DIR, "crossdomain.xml")
   219	
   220	@app.route("/img/<path:path>")
   221	async def images(path):
   222		return send_from_directory(TEMPLATES_DIR + "/img", path)
   223	
   224	@app.route("/css/<path:path>")
   225	async def css(path):
   226		return send_from_directory(TEMPLATES_DIR + "/css", path)
   227	
   228	@app.route("/js/<path:path>")
   229	async def js(path):
   230		return send_from_directory(TEMPLATES_DIR + "/js", path)
   231	
   232	## GAME STATIC
   233	
   234	
   235	@app.route("/default01.static.socialpointgames.com/static/socialempires/swf/05122012_projectiles.swf")
   236	async def similar_05122012_projectiles():
   237		return send_from_directory(ASSETS_DIR + "/swf", "20130417_projectiles.swf")
   238	
   239	@app.route("/default01.static.socialpointgames.com/static/socialempires/swf/05122012_magicParticles.swf")
   240	async def similar_05122012_magicParticles():
   241		return send_from_directory(ASSETS_DIR + "/swf", "20131010_magicParticles.swf")
   242	
   243	@app.route("/default01.static.socialpointgames.com/static/socialempires/swf/05122012_dynamic.swf")
   244	async def similar_05122012_dynamic():
   245		return send_from_directory(ASSETS_DIR + "/swf", "120608_dynamic.swf")
   246	
   247	@app.route("/default01.static.socialpointgames.com/static/socialempires/<path:path>")
   248	async def static_assets_loader(path):
   249		# return send_from_directory(ASSETS_DIR, path)
   250		if not os.path.exists(ASSETS_DIR + "/"+ path):
   251			# File does not exists in provided assets
   252			if not os.path.exists(f"{ASSETS_DIR}/../download_assets/assets/{path}"):
   253				# Download file from SP's CDN if it doesn't exist
   254	
   255				# Make directory
   256				directory = os.path.dirname(f"{ASSETS_DIR}/../download_assets/assets/{path}")
   257				if not os.path.exists(directory):
   258					os.makedirs(directory)
   259	
   260				# Download File
   261				URL = f"https://static.socialpointgames.com/static/socialempires/assets/{path}"
   262				try:
   263					response = urllib.request.urlretrieve(URL, f"{ASSETS_DIR}/../download_assets/assets/{path}")
   264				except urllib.error.HTTPError:
   265					return ("", 404)
   266	
   267				log.info(f"====== DOWNLOADED ASSET: {URL}")
   268				return send_from_directory("{ASSETS_DIR}/../download_assets/assets", path)
   269			else:
   270				# Use downloaded CDN asset
   271				log.info(f"====== USING EXTERNAL: download_assets/assets/{path}")
   272				return send_from_directory("{ASSETS_DIR}/../download_assets/assets", path)
   273		else:
   274			# Use provided asset
   275			return send_from_directory(ASSETS_DIR, path)
   276	
   277	## GAME DYNAMIC
   278	
   279	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/get_up_data.php", methods=['POST'])
   280	async def units_pack_get_data():
   281		USERID = request.values['USERID']
   282		user_key = request.values['user_key']
   283		if 'spdebug' in request.values:
   284			spdebug = request.values['spdebug']
   285		language = request.values['language']
   286	
   287		#log.info("request: "+json.dumps(request.values, indent='\t'))
   288		data, correct = check_hmac(request.values['data'])
   289		#log.info("data: "+json.dumps(data, indent='\t'))
   290	
   291		if not correct: # Invalid HMAC
   292			return (construct_hash_and_payload({
   293				"result": "error"
   294			}), 403)
   295	
   296		state = pop_unit_pack_state(USERID)
   297		retries = 100
   298		while not state:
   299			if retries < 0:
   300				return (construct_hash_and_payload({
   301					"result": "error"
   302				}), 403)
   303	
   304			retries -= 1
   305			await asyncio.sleep(0.1)
   306			state = pop_unit_pack_state(USERID)
   307	
   308		if state["n"] != int(data["n"]):
   309			return (construct_hash_and_payload({
   310				"result": "error"
   311			}), 403)
   312	
   313		randoms = state["r"]
   314		return (construct_hash_and_payload({
   315			"result": "success",
   316			"data": state["r"]
   317		}), 200)
   318	
   319	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/pvp/web/app.php/pvp/enemy", methods=['POST'])
   320	async def pvp_lookup():
   321		USERID = request.values['USERID']
   322		user_key = request.values['user_key']
   323		if 'spdebug' in request.values:
   324			spdebug = request.values['spdebug']
   325		language = request.values['language']
   326	
   327		data, correct = check_hmac(request.values['data'])
   328		if not correct: # Invalid HMAC
   329			return ("", 403)
   330	
   331		return (construct_hash_and_payload(get_enemy_info(USERID, 0)), 200)
   332	
   333	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/pvp/web/app.php/pvp/attack/begin", methods=['POST'])
   334	async def pvp_begin():
   335		USERID = request.values['USERID']
   336		user_key = request.values['user_key']
   337		if 'spdebug' in request.values:
   338			spdebug = request.values['spdebug']
   339		language = request.values['language']
   340	
   341		#log.info("request: "+json.dumps(request.values, indent='\t'))
   342		data, correct = check_hmac(request.values['data'])
   343		#log.info("data: "+json.dumps(data, indent='\t'))
   344	
   345		# data -> dict
   346		#    attacked_id -> enemy_id
   347		#    rival_name -> enemy name
   348		#    level -> attacker level
   349		#    name -> attacker name
   350		#    user_id -> user_id
   351		#    attacked_level_id -> enemy level
   352		#    [reply] -> 0 if attack is revenge
   353	
   354		if not correct:
   355			return ("", 403)
   356	
   357		is_revenge = False
   358		if "reply" in data:
   359			is_revenge = data["reply"] == 0
   360	
   361		pvp_begin_attack(data, is_revenge)
   362	
   363		return ("", 200)
   364	
   365	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/pvp/web/app.php/pvp/attack/end", methods=['POST'])
   366	async def pvp_end():
   367		USERID = request.values['USERID']
   368		user_key = request.values['user_key']
   369		if 'spdebug' in request.values:
   370			spdebug = request.values['spdebug']
   371		language = request.values['language']
   372	
   373		#log.info("request: "+json.dumps(request.values, indent='\t'))
   374		data, correct = check_hmac(request.values['data'])
   375		#log.info("data: "+json.dumps(data, indent='\t'))
   376	
   377		# data -> dict
   378		#    user_id -> user_id
   379		#    percentage -> damage% (0-1)
   380		#    level -> attacker level
   381		#    winnerId -> winner_id
   382		#    attacked_id -> enemy_id
   383		#    name -> attacker name
   384		#    resources -> stolen resources { s, f, g, w }
   385	
   386		if not correct:
   387			return ("", 403)
   388	
   389		pvp_modify_victim(data, 0)
   390	
   391		return ("", 200)
   392	
   393	@app.route("/pvp/ranking", methods=['GET'])
   394	async def pvp_ranking():
   395		if 'USERID' not in flasksession:
   396			return redirect("/")
   397		if 'GAMEVERSION' not in flasksession:
   398			return redirect("/")
   399	
   400		return render_template("pvp_ranking.html", version=version_name, player_rank=pvp_get_ranks())
   401	
   402	@app.route("/graveyard/potions", methods=['GET'])
   403	async def graveyard_potions():
   404		if 'USERID' not in flasksession:
   405			return redirect("/")
   406		if 'GAMEVERSION' not in flasksession:
   407			return redirect("/")
   408	
   409		player = session(flasksession['USERID'])
   410		can = player_can_receive_potions(player)
   411	
   412		return render_template("graveyard_potions.html", version=version_name, can_receive=can, num=POTIONS_PER_FRIEND)
   413	
   414	@app.route("/graveyard/potions/request", methods=['GET'])
   415	async def graveyard_potions_request():
   416		if 'USERID' not in flasksession:
   417			return redirect("/")
   418		if 'GAMEVERSION' not in flasksession:
   419			return redirect("/")
   420	
   421		player_ask_potions(flasksession['USERID'])
   422	
   423		return redirect("/graveyard/potions")
   424	
   425	@app.route("/friends/hire", methods=['POST'])
   426	async def external_friends_hire():
   427		if 'USERID' not in flasksession:
   428			return redirect("/")
   429		if 'GAMEVERSION' not in flasksession:
   430			return redirect("/")
   431	
   432		if "data" not in request.values:
   433			return redirect("/")
   434		data = json.loads(request.values["data"])
   435		# bx, by, town_id, bitem_id, hired_si, bitem_name
   436	
   437		item = get_item_from_id(data[3])
   438		si = get_si_info(data[3])
   439		
   440		if not item or not si:
   441			return redirect("/")
   442	
   443		hired = len(data[4].split(","))
   444		required = len(si["workers"].split(','))
   445		cost = si["worker_cost"]
   446		autohire = int(item["id"]) not in autohire_ignore_buildings
   447	
   448		return render_template("friends_hire.html", version=version_name, building=item, num=hired, required=required, cost=cost, autohire=autohire)
   449	
   450	
   451	# graph.facebook.com reroute
   452	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/graph.facebook.com/<path:path>", methods=['GET'])
   453	async def graph_fb(path):
   454		_path = path.split("/")
   455		if len(_path) != 2:
   456			return ("", 404)
   457		if _path[1] != "picture":
   458			return ("", 404)
   459		if request.values["type"] != "square":
   460			return ("", 404)
   461		
   462		uid = str(_path[0])
   463		avatar = get_target_pic(uid)
   464	
   465		if not avatar:
   466			return send_from_directory(TEMPLATES_DIR, "img/profile/default.jpg")
   467	
   468		pic = image_cache(avatar, uid)
   469		if not pic:
   470			return send_from_directory(TEMPLATES_DIR, "img/profile/default.jpg")
   471		
   472		return send_from_directory(CACHE_DIR, pic)
   473	
   474	# caches images from web to send under the graph.facebook.com reroute
   475	__image_cache = []
   476	__image_cache_filename = []
   477	
   478	def image_cache_load():
   479		global __image_cache
   480		global __image_cache_filename
   481		if not os.path.exists(CACHE_DIR):
   482			os.mkdir(CACHE_DIR)
   483		cache_json_path = os.path.join(CACHE_DIR, "cache.json")
   484		if os.path.exists(cache_json_path):
   485			data = json.load(open(cache_json_path, 'r', encoding='utf-8'))
   486			__image_cache = data["uid"]
   487			__image_cache_filename = data["img"]
   488	
   489	def image_cache_save():
   490		with open(os.path.join(CACHE_DIR, "cache.json"), 'w', encoding='utf-8') as f:
   491			data = {
   492				"uid": __image_cache,
   493				"img": __image_cache_filename
   494			}
   495			json.dump(data, f)
   496	
   497	def image_cache(url, userid):
   498		# no bullshit!
   499		userid = userid.replace(".","")
   500	
   501		if url in __image_cache:
   502			idx = __image_cache.index(url)
   503			return __image_cache_filename[idx]
   504		else:
   505			if not os.path.exists(CACHE_DIR):
   506				os.mkdir(CACHE_DIR)
   507	
   508			dest = f"{userid}.png"
   509			try:
   510				response = urllib.request.urlretrieve(url, os.path.join(CACHE_DIR, dest))
   511			except urllib.error.HTTPError:
   512				return ("", 404)
   513			__image_cache.append(url)
   514			__image_cache_filename.append(dest)
   515			image_cache_save()
   516			return dest
   517	
   518	image_cache_load()
   519	
   520	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/track_game_status.php", methods=['POST'])
   521	async def track_game_status_response():
   522		status = request.values['status']
   523		installId = request.values['installId']
   524		user_id = request.values['user_id']
   525	
   526		#log.info(f"track_game_status: status={status}, installId={installId}, user_id={user_id}. --", request.values)
   527		return ("", 200)
   528	
   529	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/get_game_config.php", methods=['GET','POST'])
   530	async def get_game_config_response():
   531		spdebug = None
   532	
   533		USERID = request.values['USERID']
   534		user_key = request.values['user_key']
   535		if 'spdebug' in request.values:
   536			spdebug = request.values['spdebug']
   537		language = request.values['language']
   538	
   539		#log.info(f"get_game_config: USERID: {USERID}. --", request.values)
   540		
   541		config_refresh(timestamp_now())
   542	
   543		return construct_hash_and_payload(get_game_config())
   544	
   545	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/get_player_info.php", methods=['POST'])
   546	async def get_player_info_response():
   547		player_user = flasksession['USERID']
   548	
   549		USERID = request.values['USERID']
   550		user_key = request.values['user_key']
   551		spdebug = request.values['spdebug'] if 'spdebug' in request.values else None
   552		language = request.values['language']
   553		neighbors = request.values['neighbors'] if 'neighbors' in request.values else None
   554		client_id = request.values['client_id']
   555		user = request.values['user'] if 'user' in request.values else None
   556		map = int(request.values['map']) if 'map' in request.values else 0
   557	
   558		log.info(f"get_player_info: USERID: {USERID}. user: {user} --", request.values)
   559	
   560		# Current Player
   561		if user is None:
   562			flasksession["TOWNID"] = map
   563			#log.info(f"SET LAST TOWN ID TO {map}")
   564			return (construct_hash_and_payload(get_player_info(USERID, flasksession['USERID'], flasksession["TOWNID"])), 200)
   565		elif user == USERID:
   566			flasksession["TOWNID"] = map
   567			#log.info(f"SET LAST TOWN ID TO {map}")
   568			return (construct_hash_and_payload(get_player_info(USERID, flasksession['USERID'], flasksession["TOWNID"])), 200)
   569		# PVP RANDOM
   570		if user == "undefined":
   571			enemy = get_pvp_search_result(USERID, 0)
   572			if not enemy:
   573				# TODO: handle no players found
   574				return ("", 404)
   575			return (construct_hash_and_payload(enemy), 200)
   576		# Arthur
   577		elif user == Constant.NEIGHBOUR_ARTHUR_GUINEVERE_1 \
   578		or user == Constant.NEIGHBOUR_ARTHUR_GUINEVERE_2 \
   579		or user == Constant.NEIGHBOUR_ARTHUR_GUINEVERE_3:
   580			return (construct_hash_and_payload(get_target_info(user, map)), 200)
   581		# Quest
   582		elif user in quest_ids or user in survival_arenas: # Dirty but quick
   583			return construct_hash_and_payload(get_quest_info(user))
   584		# Neighbor
   585		else:
   586			return (construct_hash_and_payload(get_target_info(user, map)), 200)
   587	
   588	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/get_public_player_info.php", methods=['GET'])
   589	async def get_public_player_info_response():
   590		USERID = request.values['USERID']
   591		user_key = request.values['user_key']
   592		language = request.values['language']
   593	
   594		player = get_target_session(USERID)
   595		if not player:
   596			return ("", 404)
   597	
   598		town_id = get_default_town_id(player, flasksession["GAMEVERSION"])
   599		playerInfo = player["playerInfo"]
   600		_map = player["maps"][town_id]
   601		privateState = player["privateState"]
   602		
   603		response = {
   604			"name": playerInfo["name"],
   605			"level": _map["level"],
   606			"map_names": playerInfo["map_names"],
   607			"honor_points": playerInfo["honor_points"],
   608			"country": playerInfo["country"],
   609			"last_logged_in": playerInfo["last_logged_in"],
   610			"attacks_won": playerInfo["attacks_won"],
   611			"attacks_lost": playerInfo["attacks_lost"],
   612			"pid": playerInfo["pid"],
   613			"teams": privateState["teams"]
   614		}
   615	
   616		return (response, 200)
   617	
   618	
   619	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/sync_error_track.php", methods=['POST'])
   620	async def sync_error_track_response():
   621		spdebug = None
   622	
   623		USERID = request.values['USERID']
   624		user_key = request.values['user_key']
   625		if 'spdebug' in request.values:
   626			spdebug = request.values['spdebug']
   627		language = request.values['language']
   628		error = request.values['error']
   629		current_failed = request.values['current_failed']
   630		tries = request.values['tries'] if 'tries' in request.values else None
   631		survival = request.values['survival']
   632		previous_failed = request.values['previous_failed']
   633		description = request.values['description']
   634		user_id = request.values['user_id']
   635	
   636		#log.info(f"sync_error_track: USERID: {USERID}. [Error: {error}] tries: {tries}. --", request.values)
   637		return ("", 200)
   638	
   639	@app.route("/null")
   640	async def flash_sync_error_response():
   641		sp_ref_cat = request.values['sp_ref_cat']
   642	
   643		if sp_ref_cat == "flash_sync_error":
   644			reason = "reload On Sync Error"
   645		elif sp_ref_cat == "flash_reload_quest":
   646			reason = "reload On End Quest"
   647		elif sp_ref_cat == "flash_reload_attack":
   648			reason = "reload On End Attack"
   649	
   650		#log.info("flash_sync_error", reason, ". --", request.values)
   651		return redirect("/play.html")
   652	
   653	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/command.php", methods=['POST'])
   654	async def command_response():
   655		spdebug = None
   656	
   657		USERID = request.values['USERID']
   658		user_key = request.values['user_key']
   659		if 'spdebug' in request.values:
   660			spdebug = request.values['spdebug']
   661		language = request.values['language']
   662		client_id = request.values['client_id']
   663		last_town_id = 0
   664		if "TOWNID" in flasksession:
   665			last_town_id = flasksession["TOWNID"]
   666	
   667		# log.info(f"command: USERID: {USERID}. --", request.values)
   668	
   669		data_str = request.values['data']
   670		data_hash = data_str[:64]
   671		assert data_str[64] == ';'
   672		data_payload = data_str[65:]
   673		data = json.loads(data_payload)
   674	
   675		# STOP REPLAYING COMMANDS IF DESYNC ERROR
   676		if "tries" not in data:
   677			return ({"result": "error", "error": "json", "description": "desync detected"}, 403)
   678	
   679		if "CMDERR" in flasksession:
   680			if int(data["tries"]) == 1:
   681				# new session so clear this flag
   682				flasksession.pop('CMDERR', default=None)
   683			else:
   684				# the client is stupid and will tell the server to replay the commands, this can cause data corruption
   685				return ({"result": "error", "error": "json", "description": "desync detected"}, 403)
   686	
   687		if command(USERID, data, flasksession["GAMEVERSION"], last_town_id) == CMD_STATUS_OK:
   688			return ({"result": "success"}, 200)
   689	
   690		flasksession["CMDERR"] = True
   691		return ({"result": "error", "error": "json", "description": "desync detected"}, 403)
   692	
   693	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/get_continent_ranking.php")
   694	async def get_continent_ranking_response():
   695	
   696		USERID = request.values['USERID']
   697		worldChange = request.values['worldChange']
   698		if 'spdebug' in request.values:
   699			spdebug = request.values['spdebug']
   700		town_id = request.values['map']
   701		user_key = request.values['user_key']
   702	
   703		# TODO - stub
   704		response = {
   705			"world_id": 0,
   706			"continent": [
   707				{"posicion": 0, "nivel": 1, "user_id": 1111}, # villages/AcidCaos
   708				{"posicion": 1, "nivel": 0},
   709				{"posicion": 2, "nivel": 0},
   710				{"posicion": 3, "nivel": 0},
   711				{"posicion": 4, "nivel": 0},
   712				{"posicion": 5, "nivel": 0},
   713				{"posicion": 6, "nivel": 0},
   714				{"posicion": 7, "nivel": 0}
   715			]
   716		}
   717		return(construct_hash_and_payload(response))
   718	
   719	# UNIMPLEMENTED APIS
   720	
   721	async def _api_not_implemented(request, api_call):
   722		log.info(f"API NOT IMPLEMENTED: {api_call}")
   723		log.info("request: "+json.dumps(request.values, indent='\t'))
   724		data, correct = check_hmac(request.values['data'])
   725		log.info("data: "+json.dumps(data, indent='\t'))
   726	
   727		if not correct:
   728			return ("", 403)
   729	
   730		return ("", 404)
   731	
   732	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/register_found_item.php", methods=['POST'])
   733	async def register_found_item():
   734		return await _api_not_implemented(request, "register_found_item.php")
   735	
   736	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/get_continent.php", methods=['POST'])
   737	async def get_continent():
   738		return await _api_not_implemented(request, "get_continent.php")
   739	
   740	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/get_user_world.php", methods=['POST'])
   741	async def get_user_world():
   742		return await _api_not_implemented(request, "get_user_world.php")
   743	
   744	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/report_error.php", methods=['POST'])
   745	async def report_error():
   746		return await _api_not_implemented(request, "report_error.php")
   747	
   748	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/cancel_tournament.php", methods=['POST'])
   749	async def tournaments_cancel_tournament():
   750		return await _api_not_implemented(request, "tournaments/cancel_tournament.php")
   751	
   752	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/create_tournament.php", methods=['POST'])
   753	async def tournaments_create_tournament():
   754		return await _api_not_implemented(request, "tournaments/create_tournament.php")
   755	
   756	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/join_tournament.php", methods=['POST'])
   757	async def tournaments_join_tournament():
   758		return await _api_not_implemented(request, "tournaments/join_tournament.php")
   759	
   760	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/start_tournament_match.php", methods=['POST'])
   761	async def tournaments_start_tournament_match():
   762		return await _api_not_implemented(request, "tournaments/start_tournament_match.php")
   763	
   764	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/finish_tournament_match.php", methods=['POST'])
   765	async def tournaments_finish_tournament_match():
   766		return await _api_not_implemented(request, "tournaments/finish_tournament_match.php")
   767	
   768	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/clean_tournament.php", methods=['POST'])
   769	async def tournaments_clean_tournament():
   770		return await _api_not_implemented(request, "tournaments/clean_tournament.php")
   771	
   772	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/leave_tournament.php", methods=['POST'])
   773	async def tournaments_leave_tournament():
   774		return await _api_not_implemented(request, "tournaments/leave_tournament.php")
   775	
   776	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/kompu_try.php", methods=['POST'])
   777	async def kompu_try():
   778		return await _api_not_implemented(request, "tournaments/kompu_try.php")
   779	
   780	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/kompu_hurry_up.php", methods=['POST'])
   781	async def kompu_hurry_up():
   782		return await _api_not_implemented(request, "tournaments/kompu_hurry_up.php")
   783	
   784	@app.route("/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/tournaments/clean_assaults.php", methods=['POST'])
   785	async def clean_assaults():
   786		return await _api_not_implemented(request, "tournaments/clean_assaults.php")
   787	
   788	
   789	########
   790	# MAIN #
   791	########
   792	
   793	log.info(" [+] Running server...")
   794	
   795	if __name__ == '__main__':
   796		app.secret_key = 'SECRET_KEY'
   797		# TODO: post to console this after running the app
   798		if logging.getLogger('werkzeug').disabled:
   799			log.info(f" * Running on http://{host}:{port}")
   800		app.run(host=host, port=port, debug=False)
   801		```
# KOD: get_player_info.py
```
     1	import os
     2	import logging
     3	from quests import get_quest_map
     4	from sessions import *
     5	from engine import timestamp_now
     6	from version import save_reset_stuff
     7	
     8	log = logging.getLogger('__main__')
     9	
    10	def get_player_info(USERID, player_userid = None, town_id = 0):
    11		save = session(USERID)
    12		friends = neighbors(USERID)
    13	
    14		if player_userid == USERID:
    15			save_reset_stuff(save, True)
    16	
    17		# player
    18		response = {
    19			"result": "ok",
    20			"processed_errors": 0,
    21			"timestamp": timestamp_now(),
    22			"playerInfo": save["playerInfo"],
    23			"map": save["maps"][town_id],
    24			"privateState": save["privateState"],
    25			"neighbors": friends
    26		}
    27		return response
    28	
    29	def get_target_info(userid, town_id = 0):
    30		save = get_target_session(userid)
    31		pvp_simulate_resources(save, userid, town_id)
    32	
    33		save_reset_stuff(save, False)
    34	
    35		response = {
    36			"result": "ok",
    37			"processed_errors": 0,
    38			"timestamp": timestamp_now(),
    39			"playerInfo": save["playerInfo"],
    40			"map": save["maps"][town_id],
    41			"privateState": save["privateState"],
    42			"neighbors": []
    43		}
    44		return response
    45	
    46	def get_target_pic(userid):
    47		save = get_target_session(userid)
    48		if not save:
    49			return None
    50		return save["playerInfo"]["pic"]
    51		
    52	def get_enemy_info(userid, town_id = 0):
    53		enemy_id = pvp_enemy(userid, town_id)
    54		if not enemy_id:
    55			# TODO: see if there's a better way of telling the game client we found nobody
    56			response = {
    57				"id": None,
    58				"result": "error",
    59				"data": None
    60			}
    61			return response
    62	
    63		set_pvp_enemy_for(userid, enemy_id)
    64		response = {
    65			"id": userid,
    66			"result": "success",
    67			"data": {}
    68		}
    69		return response
    70	
    71	def get_pvp_search_result(userid, town_id):
    72		enemy_id = get_pvp_enemy_for(userid)
    73		if not enemy_id:
    74			return None
    75	
    76		save = get_pvp_session(enemy_id)
    77		pvp_simulate_resources(save, enemy_id, town_id)
    78	
    79		save_reset_stuff(save, False)
    80		
    81		response = {
    82			"result": "ok",
    83			"processed_errors": 0,
    84			"timestamp": timestamp_now(),
    85			"playerInfo": save["playerInfo"],
    86			"map": save["maps"][town_id],
    87			"privateState": save["privateState"],
    88			"neighbors": []
    89		}
    90		return response
    91	
    92	def get_quest_info(quest_id, town_id = 0):
    93		try:
    94			quest = get_quest_map(quest_id)
    95		except:
    96			return { "result": "error" }
    97		if not quest:
    98			return { "result": "error" }
    99	
   100		response = {
   101			"result": "ok",
   102			"processed_errors": 0,
   103			"timestamp": timestamp_now(),
   104			"playerInfo": quest["playerInfo"],
   105			"map": quest["maps"][town_id],
   106			"privateState": quest["privateState"],
   107			"neighbors": []
   108		}
   109		return response
```
# KOD: command.py
```
     1	import json
     2	import logging
     3	import traceback
     4	
     5	from datetime import datetime
     6	from sessions import session, save_session
     7	from op import *
     8	
     9	CMD_STATUS_OK = 0
    10	CMD_STATUS_NOT_IMPLEMENTED = 1
    11	CMD_STATUS_FAIL = 2
    12	CMD_STATUS_ERROR = 3
    13	
    14	log = logging.getLogger('__main__')
    15	
    16	# command OK
    17	def _OK(player, cmd, args):
    18		name = player["playerInfo"]["name"]
    19		log.info(f"[C] OK: [{name}] -> {cmd} {args}")
    20		return CMD_STATUS_OK
    21	
    22	def _NOTOK(player, cmd, args):
    23		name = player["playerInfo"]["name"]
    24		log.warning(f"[C] FAILED: [{name}] -> {cmd} {args}")
    25		return CMD_STATUS_FAIL
    26	
    27	def _ERROR(player, cmd, args, err):
    28		name = player["playerInfo"]["name"]
    29		log.error(f"[C] CRASH: [{name}] -> {cmd} {args}\n{traceback.format_exc()}")
    30		return CMD_STATUS_ERROR
    31	
    32	def NOT_IMPLEMENTED(player, cmd, args, gameversion, last_town_id):
    33		name = player["playerInfo"]["name"]
    34		log.warning(f"[C] UNKNOWN: [{name}] -> {cmd} {args}")
    35		return CMD_STATUS_NOT_IMPLEMENTED
    36	
    37	def EXCEPTION(player, cmd, args, gameversion, last_town_id):
    38		raise Exception("Command exception")
    39	
    40	commands = {
    41		# utils ---------------------------------------------------------------------------------------------------
    42		"set_variables":					cmd_set_variables,
    43		"fast_forward":						cmd_ff,
    44		"game_status":						cmd_game_status,
    45		"ping":								cmd_ping,
    46		# map item placement --------------------------------------------------------------------------------------
    47		"buy":								cmd_buy,
    48		"buy_cash":							cmd_buy_cash,
    49		"move":								cmd_move,
    50		"orient":							cmd_orient,
    51		"sell":								cmd_sell,
    52		"pop_sell":							cmd_pop_sell,
    53		"kill":								cmd_kill,
    54		# production buildings ------------------------------------------------------------------------------------
    55		"activate":							cmd_activate,
    56		"collect_new":						cmd_collect_new,
    57		"buy_si_help":						cmd_buy_si_help,
    58		"finish_si":						cmd_finish_si,
    59		# building queues and soul mixer --------------------------------------------------------------------------
    60		"push_unit":						cmd_push_unit,
    61		"pop_unit":							cmd_pop_unit,
    62		"push_queue_unit":					cmd_push_queue_unit,
    63		"speed_up_queue":					cmd_speed_up_queue,
    64		"pop_queue_unit":					cmd_pop_queue_unit,
    65		"unqueue_unit":						cmd_unqueue_unit,
    66		"buy_powerups":						cmd_sm_powerup,			# soul mixer powerup
    67		# item storage --------------------------------------------------------------------------------------------
    68		"store_item":						cmd_store_item,
    69		"store_item_frombug":				cmd_store_item,
    70		"place_gift":						cmd_place_gift,
    71		"place_stored_item":				cmd_place_stored_item,
    72		"sell_gift":						cmd_sell_gift,
    73		"sell_stored_item":					cmd_sell_stored_item,
    74		"sell_iphone_item":					NOT_IMPLEMENTED,
    75		# warehouse -----------------------------------------------------------------------------------------------
    76		"add_unit_warehouse":				cmd_add_warehoused_item,
    77		"place_warehoused_item":			cmd_place_warehoused_item,
    78		"buy_warehouse_capacity":			NOT_IMPLEMENTED,	# not used
    79		"buy_warehouse_capacity_single":	cmd_buy_warehouse_capacity,
    80		"reset_warehouse":					cmd_reset_warehouse,
    81		# graveyard -----------------------------------------------------------------------------------------------
    82		"resurrect_hero":					cmd_resurrect_hero,
    83		"graveyard_buy_potions":			cmd_graveyard_buy_potions,
    84		"reset_potions_received":			cmd_graveyard_reset_potions_received,
    85		# spell book ----------------------------------------------------------------------------------------------
    86		"buy_mana_new":						cmd_buy_mana,
    87		"buy_magic":						cmd_buy_magic,
    88		"use_magic":						cmd_use_magic,
    89		# weather machine -----------------------------------------------------------------------------------------
    90		"unlock_skin":						cmd_unlock_skin,
    91		"set_skin":							cmd_set_skin,
    92		# time machine --------------------------------------------------------------------------------------------
    93		"buy_time_packet":					cmd_tm_buy_packet,
    94		"time_ff":							cmd_tm_use_packet,
    95		# great church --------------------------------------------------------------------------------------------
    96		"increase_population":				cmd_increase_population,
    97		# allies market -------------------------------------------------------------------------------------------
    98		"set_resource_allies":				cmd_set_resource_allies,
    99		# round table ---------------------------------------------------------------------------------------------
   100		"assist_send_feed":					cmd_roundtable_ask_help,
   101		# recruitment prizes --------------------------------------------------------------------------------------
   102		"finish_si_recruitment":			cmd_finish_si_recruitment,
   103		# dragon nest ---------------------------------------------------------------------------------------------
   104		"activate_dragon":					cmd_activate_dragon,
   105		"desactivate_dragon":				cmd_deactivate_dragon,
   106		"next_dragon":						cmd_next_dragon,
   107		"next_step":						cmd_next_step_dragon,
   108		"buy_step_cash":					cmd_buy_step_dragon,
   109		"reset_dragon":						cmd_reset_dragon,
   110		# monster nest --------------------------------------------------------------------------------------------
   111		"activate_monster":					cmd_activate_monster,
   112		"desactivate_monster":				cmd_deactivate_monster,
   113		"next_monster":						cmd_next_monster,
   114		"next_monster_step":				cmd_next_step_monster,
   115		"buy_monster_step_cash":			cmd_buy_step_monster,
   116		"reset_monster":					cmd_reset_monster,
   117		# dragon riding -------------------------------------------------------------------------------------------
   118		"rider_select":						cmd_rider_select,
   119		"rider_next_step":					cmd_rider_next_step,
   120		"rider_buy_step_cash":				cmd_rider_buy_step,
   121		"rider_reset":						cmd_rider_reset,
   122		# bahamut temple ------------------------------------------------------------------------------------------
   123		"add_unit_temple":					cmd_nop,	# not used
   124		"next_temple_step":					cmd_sb_next_step,
   125		"buy_temple_step_cash":				cmd_sb_buy_step_cash,
   126		"reset_temple":						cmd_sb_reset,
   127		# hell forge island (event) -------------------------------------------------------------------------------
   128		"collect_game_add_item":			cmd_hellforge_add_item,
   129		"collect_game_speed_up":			cmd_hellforge_speed_up,
   130		"collect_game_buy_all":				cmd_hellforge_buy_all,
   131		"collect_game_reward_given":		cmd_hellforge_reward_given,
   132		"collect_game_update_timestamp":	cmd_hellforge_update_ts,
   133		"buy_viral_offer_friend":			cmd_event_buy_friend,
   134		"buy_viral_offer_all":				cmd_event_buy_friend_all,
   135		"reward_viral_offer":				cmd_event_get_reward,
   136		# PopupFirstBuy (event) -----------------------------------------------------------------------------------
   137		"set_first_purchase_timestamp":		cmd_set_first_purchase_ts,
   138		"buy_first_purchase":				cmd_buy_first_purchase,
   139		# missions/goals ------------------------------------------------------------------------------------------
   140		"complete_mission":					cmd_complete_goal,
   141		"reward_mission":					cmd_reward_goal,
   142		"reset_completed_missions":			cmd_reset_goals,
   143		# daily bonus (old) ---------------------------------------------------------------------------------------
   144		"win_bonus":						cmd_win_bonus,
   145		# player general ------------------------------------------------------------------------------------------
   146		"expand":							cmd_expand,
   147		"name_map":							cmd_name_map,
   148		"buy_map":							cmd_buy_map,
   149		"set_strategy":						cmd_set_strategy,
   150		"exchange_cash_new":				cmd_exchange_cash,
   151		"complete_tutorial":				cmd_complete_tutorial,
   152		"rt_level_up":						cmd_rt_level_up,
   153		"rt_publish_score":					cmd_rt_publish_score,
   154		"rt_publish_achievement_unit":		cmd_rt_publish_achievement_unit,
   155		"set_help_map":						cmd_set_help_map,
   156		"admin_add_animal":					cmd_admin_add_animal,
   157		# item collections ----------------------------------------------------------------------------------------
   158		"add_collectable":					cmd_add_collectable,
   159		"finish_collection":				cmd_finish_collection,
   160		# unit collections ----------------------------------------------------------------------------------------
   161		"buy_stored_item_cash":				cmd_buy_stored_item_cash,
   162		"unit_collections_completed":		cmd_unit_collections_completed,
   163		# chapters (old version only) -----------------------------------------------------------------------------
   164		"collect_treasure":					cmd_collect_treasure,
   165		"set_quest_var":					cmd_set_quest_var,
   166		# quests, tournament --------------------------------------------------------------------------------------
   167		"set_attack_team":					cmd_set_attack_team,
   168		"start_quest":						cmd_start_quest,
   169		"start_quest_new":					cmd_start_quest_new,
   170		"end_quest":						cmd_end_quest,
   171		# pvp -----------------------------------------------------------------------------------------------------
   172		"buy_shield":						cmd_buy_shield,
   173		"reset_shield":						cmd_reset_shield,
   174		"get_enemy_new":					cmd_pvp_get_enemy_new,
   175		"begin_attack_new":					cmd_pvp_begin_attack_new,
   176		"end_attack":						cmd_pvp_end_attack,
   177		"end_attack_new":					cmd_pvp_end_attack_new,
   178		# market --------------------------------------------------------------------------------------------------
   179		"trade_resource_b":					cmd_market_trade_resource,
   180		# shop ----------------------------------------------------------------------------------------------------
   181		"buy_super_offer_pack":				cmd_buy_super_offer_pack,
   182		"buy_offer_pack":					cmd_buy_offer_pack,
   183		# unit packs ----------------------------------------------------------------------------------------------
   184		"buy_unit_pack":					cmd_buy_unit_pack,
   185		"store_add_items":					cmd_store_add_items,
   186		# neighbour assist ----------------------------------------------------------------------------------------
   187		"assist_neighbor":					cmd_assist_neighbor,
   188		"assist_neighbor_new":				cmd_assist_neighbor_new,
   189		"clean_received_assists":			cmd_clean_received_assists,
   190		"assist_receive":					cmd_assist_receive,
   191		# darts (old version only) --------------------------------------------------------------------------------
   192		"darts_reset":						cmd_darts_reset,
   193		"darts_new_free":					cmd_darts_new_free,
   194		"darts_shoot_balloon":				cmd_darts_shoot_balloon,
   195		# survival maps (old versions only) -----------------------------------------------------------------------
   196		"add_survival_vida_extra":			cmd_survival_buy_life,
   197		"buy_survival_map":					cmd_survival_buy_map,
   198		"start_survival":					cmd_survival_start,
   199		"end_survival":						cmd_survival_end
   200	}
   201	
   202	def command(USERID, data, gameversion, last_town_id):
   203		timestamp = data["ts"]
   204		first_number = data["first_number"]
   205		accessToken = data["accessToken"]
   206		tries = data["tries"]
   207		publishActions = data["publishActions"]
   208		commands = data["commands"]
   209	
   210		for i, comm in enumerate(commands):
   211			cmd = comm["cmd"]
   212			args = comm["args"]
   213			status = do_command(USERID, cmd, args, gameversion, last_town_id)
   214			if status == CMD_STATUS_ERROR or status == CMD_STATUS_FAIL:
   215				# error out on these instantly
   216				return status
   217	
   218		save_session(USERID) # Save session
   219	
   220		return CMD_STATUS_OK
   221	
   222	def do_command(USERID, cmd, args, gameversion, last_town_id):
   223		save = session(USERID)
   224	
   225		if cmd in commands:
   226			try:
   227				result = commands[cmd](save, cmd, args, gameversion, last_town_id)
   228			except Exception as err:
   229				# traceback.print_exc()
   230				return _ERROR(save, cmd, args, err)
   231				
   232	
   233			if result == True:
   234				return _OK(save, cmd, args)
   235			else:
   236				return _NOTOK(save, cmd, args)
   237		else:
   238			return NOT_IMPLEMENTED(save, cmd, args, gameversion, last_town_id)```
# KOD: server_hmac.py
```
     1	import hmac
     2	import hashlib
     3	import json
     4	
     5	# SPECIAL THANKS TO: wireframe_0
     6	_SERVER_KEY = "3m0d3pwiupoetn7ysa02"
     7	
     8	def hash_(payload, key = _SERVER_KEY):
     9		return hmac.new(key.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).digest()
    10	
    11	def construct_hash_and_payload(payload, key = _SERVER_KEY):
    12		payload = json.dumps(payload)
    13		return f"{hash_(payload, key).hex()};{payload}"
    14	
    15	def check_hmac(payload):
    16		hmac_hash = payload[:payload.index(";")]
    17		data = payload[payload.index(";")+1:]
    18		return json.loads(data), hash_(data).hex() == hmac_hash```
# KOD: server_config.json
```
     1	{
     2		"server": 
     3		{
     4			"ip":								"127.0.0.1",
     5			"port":								5050,
     6			"write_logs":						false,
     7			"allow_save_reloading":				false
     8		},
     9		"pvp": 
    10		{
    11			"shield_hours_after_attack_pvp":	12,
    12			"shield_hours_after_attack_pve":	12,
    13			"shield_allow_original_bug":		true,
    14			"allow_shield_stacking":			false,
    15			"resource_stealing_enabled":		true,
    16			"resource_regeneration_hours":		48,
    17			"time_limit_minutes":				7,
    18			"resource_cap_multiplier":			25,
    19			"search": 
    20			{
    21				"max_attempts":					2200,
    22				"attempts_before_expanding":	200,
    23				"level_range":					10
    24			}
    25		},
    26		"shop":
    27		{
    28			"rotation_hours":					48,
    29			"max_factions":						2,
    30			"max_items_full_random":			80,
    31			"full_random":						false,
    32			"spooktober":						true,
    33			"always_enabled": 
    34			[
    35	
    36			]
    37		},
    38		"misc": 
    39		{
    40			"daily_bonus_repeatable":			false,
    41			"quests_reset_hours":				6,
    42			"graveyard_max_slots":				10000,
    43			"graveyard_max_each_unit":			100,
    44			"graveyard_potions_per_friend":		1,
    45			"banned_items":						[],
    46			"assign_random_avatars":			false
    47		},
    48		"events": 
    49		[
    50			{
    51				"event":						"EASTER_DRAGON",
    52				"active":						false,
    53				"date":							"10-20-2025",
    54				"days":							7
    55			},
    56			{
    57				"event":						"HELL_FORGE_ISLAND",
    58				"active":						true,
    59				"date":							"10-20-2025",
    60				"days":							7
    61			},
    62			{
    63				"event":						"IVORY_CHALLENGE",
    64				"active":						false,
    65				"date":							"10-20-2025",
    66				"days":							7
    67			},
    68			{
    69				"event":						"IVORY_CHALLENGE_DUPLICATE",
    70				"active":						false,
    71				"date":							"12-30-1970",
    72				"days":							0
    73			},
    74			{
    75				"event":						"NIGHT_FORGE",
    76				"active":						false,
    77				"date":							"10-20-2025",
    78				"days":							7
    79			}
    80		]
    81	}```
# KOD: avatars.py
```
     1	import json
     2	import logging
     3	import os
     4	import random
     5	from bundle import TEMPLATES_DIR, CONFIG_DIR
     6	from server_config import get_server_config
     7	
     8	log = logging.getLogger('__main__')
     9	
    10	__user_avatars = []
    11	
    12	def load_avatars():
    13		global __user_avatars
    14	
    15		try:
    16			avatars = json.load(open(os.path.join(CONFIG_DIR, "avatars.json")))
    17	
    18			__user_avatars = [{
    19				"url": "",
    20				"name": "Default Avatar"
    21			}]
    22	
    23			host = get_server_config()["server"]["ip"]
    24			port = get_server_config()["server"]["port"]
    25			base_url = f"http://{host}:{port}/"
    26	
    27			for a in avatars:
    28				__user_avatars.append({
    29					"url": f"{base_url}{a}",
    30					"name": avatars[a]
    31				})
    32	
    33			log.info(" [+] Avatars initialized!")
    34		except:
    35			log.info(" [!] Failed to load avatars.json")
    36			__user_avatars = [{
    37				"url": "",
    38				"name": "Default"
    39			}]
    40	
    41	def _create_avatar_json():
    42		path = os.path.join(TEMPLATES_DIR, "img/profile/user")
    43	
    44		avatars = {}
    45	
    46		for file in os.listdir(path):
    47			avatars[f"img/profile/user/{file}"] = file 
    48	
    49		with open(os.path.join(CONFIG_DIR, "avatars.json"), 'w') as f:
    50			json.dump(avatars, f, indent='\t')
    51	
    52	# random excluding default avatar, returns default avatar if none are defined
    53	def get_random_avatar():
    54		num = len(__user_avatars)
    55		if num <= 1:
    56			return __user_avatars[0]
    57	
    58		return __user_avatars[random.randint(1, num - 1)]
    59	
    60	def assign_random_avatar(save):
    61		playerInfo = save["playerInfo"]
    62		if not "pic" in playerInfo:
    63			playerInfo["pic"] = get_random_avatar()["url"]
    64			return
    65		if playerInfo["pic"] == "":
    66			playerInfo["pic"] = get_random_avatar()["url"]
    67			return
    68	
    69	def get_avatars():
    70		return __user_avatars
    71	
    72	load_avatars()```
# KOD: sessions.py (satır 1-120 ve 340-760)
```
     1	import json
     2	import os
     3	import copy
     4	import shutil
     5	import uuid
     6	import random
     7	import logging
     8	import re
     9	from flask import session
    10	# from flask_session import SqlAlchemySessionInterface, current_app
    11	
    12	log = logging.getLogger('__main__')
    13	
    14	# grab server settings
    15	from server_config import get_server_config
    16	
    17	from version import version_code
    18	from engine import *
    19	from version import migrate_loaded_save
    20	from constants import Constant
    21	from get_game_config import get_game_config
    22	from avatars import assign_random_avatar
    23	from bundle import VILLAGES_DIR, SAVES_DIR, ENEMIES_DIR, FRIENDS_DIR
    24	
    25	__villages = {}  # ALL static neighbors (excluding friend/ and enemy/)
    26	__saves = {}  # ALL saved villages
    27	
    28	# friend info
    29	__friend_info = {}
    30	__friend_info_neighbor = {}
    31	
    32	# PVP ---------------------------------------------------------------------------
    33	# PVP SEARCH SETTINGS
    34	_PVP_SEARCH_MAX_RETRIES = get_server_config()["pvp"]["search"]["max_attempts"]
    35	_PVP_SEARCH_RETRIES_BEFORE_EXPAND = get_server_config()["pvp"]["search"]["attempts_before_expanding"]
    36	_PVP_SEARCH_LEVEL_RANGE = get_server_config()["pvp"]["search"]["level_range"] # -that, +that
    37	
    38	# Any saves under this are excluded from search
    39	# This is because PVP unlocks at level 8 in the game client
    40	_PVP_MIN_LEVEL = 8 
    41	
    42	# How long the PVP Shield will be enabled on the player you attack
    43	# after finishing the attack. Set to 0 to disable, default is 12h (0.5 days)
    44	_PVP_SHIELD_AFTER_ATTACK_SAVES = int(get_server_config()["pvp"]["shield_hours_after_attack_pvp"] * 3600)
    45	_PVP_SHIELD_AFTER_ATTACK_STATIC = int(get_server_config()["pvp"]["shield_hours_after_attack_pve"] * 3600)
    46	
    47	# Resource stealing settings
    48	_PVP_RESOURCE_STEALING = get_server_config()["pvp"]["resource_stealing_enabled"]
    49	_PVP_RESOURCE_GENERATION_HOURS = get_server_config()["pvp"]["resource_regeneration_hours"]
    50	
    51	# PVP pool data
    52	__pvp_data = {}
    53	__pvp_pool = []
    54	__pvp_search_result = {}
    55	__pvp_active_data = {}
    56	
    57	# PVP blacklist - arthur maps
    58	_pvp_pool_blacklist = []
    59	# blacklist arthur IDs
    60	for uid in arthur_ids:
    61		_pvp_pool_blacklist.append(uid)
    62	# -------------------------------------------------------------------------------
    63	
    64	# Unit Packs states
    65	__unit_pack_state = {}
    66	
    67	__initial_village = json.load(open(os.path.join(VILLAGES_DIR, "initial.json")))
    68	# __initial_village1407 = json.load(open(os.path.join(VILLAGES_DIR, "initial1407.json")))
    69	
    70	__assign_avatars = get_server_config()["misc"]["assign_random_avatars"]
    71	
    72	SESSION_SAVE = 0		# player save
    73	SESSION_VILLAGE = 1		# arthur
    74	SESSION_ENEMY = 2		# enemy folder 
    75	SESSION_FRIEND = 3		# friend folder
    76	
    77	# Intially load saved villages
    78	def load_saved_villages():
    79		global __villages
    80		global __saves
    81		global __friend_info
    82		global __friend_info_neighbor
    83	
    84		global __pvp_data
    85		global __pvp_pool
    86		global __pvp_search_result
    87		global __pvp_active_data
    88		global __unit_pack_state
    89	
    90		check_saves()
    91		load_saves(True)
    92		load_static_villages(True)
    93		copy_static_friends()
    94		load_friends(True)
    95		load_enemies(True)
    96	
    97		pvp_pool_size = len(__pvp_pool)
    98		log.info(f" [*] PVP pool size: {pvp_pool_size}")
    99	
   100	def check_saves():
   101		if not os.path.exists(SAVES_DIR):
   102			try:
   103				log.info(f"Creating '{SAVES_DIR}' folder...")
   104				os.mkdir(SAVES_DIR)
   105			except:
   106				log.info(f"Could not create '{SAVES_DIR}' folder.")
   107				exit(1)
   108		if not os.path.isdir(SAVES_DIR):
   109			log.info(f"'{SAVES_DIR}' is not a folder... Move the file somewhere else.")
   110			exit(1)
   111	
   112	def reload_saves():
   113		global __saves
   114		__saves = {}
   115	
   116		load_saves()
   117	
   118		pvp_pool_size = len(__pvp_pool)
   119		log.info(f" [*] PVP pool size: {pvp_pool_size}")
   120	
   340	def set_unit_pack_state(userid, randoms):
   341		__unit_pack_state[userid] = {
   342			"n": len(randoms),
   343			"r": randoms
   344		}
   345	
   346	def get_unit_pack_state(userid):
   347		if userid in __unit_pack_state:
   348			return __unit_pack_state[userid]
   349		return None
   350	
   351	def pop_unit_pack_state(userid):
   352		if userid in __unit_pack_state:
   353			state = __unit_pack_state.pop(userid)
   354			return state
   355		return None
   356	
   357	def pvp_pool_add(userid, village, session_type, town_id = 0):
   358		if not pvp_pool_allowed(userid, village, town_id):
   359			return
   360	
   361		try:
   362			__pvp_data[userid] = pvp_data(village, session_type, town_id)
   363		except KeyError:
   364			# migration usually fails if a save is outdated, migration is forced by making sure the version key is in the save
   365			village["version"] = "fixme"
   366			migrate_loaded_save(village)
   367			save_target_session(userid, village, session_type)
   368	
   369			__pvp_data[userid] = pvp_data(village, session_type, town_id)
   370	
   371		if "userid" not in __pvp_pool:
   372			__pvp_pool.append(userid)
   373	
   374	# modifies stored PVP data for player
   375	def pvp_pool_modify(player, town_id = 0):
   376		userid = player["playerInfo"]["pid"]
   377		if not pvp_pool_allowed(userid, player, town_id):
   378			return
   379	
   380		pvp_data_update(userid, player, town_id)
   381	
   382	def pvp_pool_allowed(userid, village, town_id = 0):
   383		# pvp not allowed for these saves
   384		if userid in _pvp_pool_blacklist:
   385			return False
   386	
   387		return True
   388	
   389	# set pvp attack begin/end state
   390	def pvp_begin_attack(request, is_revenge = False):
   391		userid = request["user_id"]
   392		__pvp_active_data[userid] ={
   393			"revenge": is_revenge,
   394			"target": request["attacked_id"]
   395		}
   396	
   397	def pvp_end_attack(userid):
   398		if userid not in __pvp_active_data:
   399			return None
   400	
   401		data = __pvp_active_data[userid]
   402		del __pvp_active_data[userid]
   403		return data
   404	
   405	# set pvp enemy search result for this user
   406	def set_pvp_enemy_for(userid, enemyid):
   407		if not enemyid:
   408			del __pvp_search_result[userid]
   409			return
   410	
   411		__pvp_search_result[userid] = enemyid
   412	
   413	# get search result
   414	def get_pvp_enemy_for(userid):
   415		if userid not in __pvp_search_result:
   416			return None
   417	
   418		enemyid = __pvp_search_result[userid]
   419		del __pvp_search_result[userid]
   420		return enemyid
   421	
   422	# get random pvp enemy
   423	def pvp_enemy(my_userid, town_id):
   424		me = session(my_userid)
   425		level = me["maps"][town_id]["level"]
   426		ts_now = timestamp_now()
   427	
   428		# search favors players around your level
   429		# if pvp shield is on, the enemy is skipped
   430	
   431		range_min = max(_PVP_MIN_LEVEL, level - _PVP_SEARCH_LEVEL_RANGE)
   432		range_max = level + _PVP_SEARCH_LEVEL_RANGE
   433		retries = 0
   434		retries_level = 0
   435		while retries < _PVP_SEARCH_MAX_RETRIES:
   436			if retries_level >= _PVP_SEARCH_RETRIES_BEFORE_EXPAND:
   437				retries_level = 0
   438				range_min = max(8, range_min - _PVP_SEARCH_LEVEL_RANGE)
   439				range_max += _PVP_SEARCH_LEVEL_RANGE
   440	
   441			retries += 1
   442			retries_level += 1
   443	
   444			user = random.choice(__pvp_pool)
   445			if user == my_userid:
   446				continue
   447	
   448			data = __pvp_data[user]
   449	
   450			# check if shield is on and level is in range
   451			if ts_now < data["shield"]:
   452				continue
   453			if data["level"] < range_min or data["level"] > range_max:
   454				continue
   455	
   456			# log.info(json.dumps(data, indent="\t"))
   457	
   458			log.info(f"PVP enemy found after {retries} retries: {user}")
   459			return user
   460	
   461		log.info("No enemy found! :(")
   462		return None
   463	
   464	def pvp_simulate_resources(save, userid, town_id = 0):
   465		pool_data = get_pvp_data(userid)
   466		if not pool_data:
   467			return
   468	
   469		session_type = pool_data["type"]
   470		
   471		# if in friend/ or enemy/, simulate resources being lost and gained over time
   472		if session_type == SESSION_FRIEND or session_type == SESSION_ENEMY:
   473			hours = int((timestamp_now() - save["privateState"]["shieldEndTime"]) / 3600)
   474			#log.info(f"hours since last shield: {hours}")
   475			res_multiplier = min(1.0, max(0.125, float(hours) / _PVP_RESOURCE_GENERATION_HOURS))
   476			#log.info(f"res_multiplier = {res_multiplier}")
   477			_map = save["maps"][town_id]
   478	
   479			# this does not modify the save, it's just client side
   480			_map["coins"] = max(0, int(_map["coins"] * res_multiplier))
   481			_map["food"] = max(0, int(_map["food"] * res_multiplier))
   482			_map["wood"] = max(0, int(_map["wood"] * res_multiplier))
   483			_map["stone"] = max(0, int(_map["stone"] * res_multiplier))
   484	
   485	def pvp_data(player, session_type, town_id = 0):
   486		data = {
   487			"level": player["maps"][town_id]["level"],
   488			"shield": player["privateState"]["shieldEndTime"],
   489			"type": session_type,
   490		}
   491		return data
   492	
   493	def get_pvp_data(userid):
   494		if userid in __pvp_pool:
   495			return __pvp_data[userid]
   496		return None
   497	
   498	def pvp_data_update(userid, player, town_id = 0):
   499		data = __pvp_data[userid]
   500		data["level"] = player["maps"][town_id]["level"]
   501		data["shield"] = player["privateState"]["shieldEndTime"]
   502	
   503	def pvp_modify_victim(request, town_id = 0):
   504		userid = request["attacked_id"]
   505		resources = request["resources"]
   506	
   507		if userid not in __pvp_data:
   508			return
   509		data = __pvp_data[userid]
   510		session_type = data["type"]
   511	
   512		save = get_target_session(userid)
   513		if not save:
   514			return
   515	
   516		stealing_allowed = False
   517	
   518		if session_type == SESSION_VILLAGE:		# not allowed for static!
   519			return
   520		if session_type == SESSION_SAVE:
   521			stealing_allowed = True
   522	
   523		ts_now = timestamp_now()
   524	
   525		# grab some extra data
   526		extra = pvp_end_attack(request["user_id"])
   527	
   528		# calculate honor points
   529		is_winner = request["winnerId"] == request["user_id"]
   530		cfg_globals = get_game_config()["globals"]
   531		honor = cfg_globals["HONOR_POINT_PVP_WIN_ATTACK"]
   532		if not is_winner:
   533			honor = int(round(100 * (1.0 - request["percentage"]) / 10) * cfg_globals["HONOR_POINT_PVP_LOSE_ATTACK"])
   534	
   535		attacker = session(request["user_id"])
   536		attacker["playerInfo"]["honor_points"] += honor
   537	
   538		# modify wins / loses
   539		# not sure if this should sync up with goals but lets do it anyway
   540		if is_winner:
   541			attacker["playerInfo"]["attacks_won"] += 1
   542			attacker["privateState"]["attacksWon"] += 1
   543		else:
   544			attacker["playerInfo"]["attacks_lost"] += 1
   545			attacker["privateState"]["attacksLost"] += 1
   546	
   547		# give PVP shield to victim
   548		time_extend = _PVP_SHIELD_AFTER_ATTACK_STATIC
   549		if session_type == SESSION_SAVE:
   550			time_extend = _PVP_SHIELD_AFTER_ATTACK_SAVES
   551	
   552		save["privateState"]["shieldEndTime"] = int(max(save["privateState"]["shieldEndTime"], int(ts_now + time_extend)))
   553	
   554		# steal resources if allowed (saves only)
   555		if _PVP_RESOURCE_STEALING and stealing_allowed:
   556			pvp_steal_resources(save, town_id, resources, is_winner)
   557	
   558		# update pool data
   559		pvp_pool_modify(save, town_id)
   560	
   561		# update attack log
   562		pvp_push_attack_log(save, request, extra, get_target_session(request["user_id"]))
   563	
   564		save_target_session(userid, save, session_type)
   565	
   566	def assist_neighbor(userid, town_id, assists, assistant_id):
   567		if userid not in __pvp_data:
   568			return True
   569		data = __pvp_data[userid]
   570		session_type = data["type"]
   571	
   572		save = get_target_session(userid)
   573		if not save:
   574			return True
   575	
   576		modify_allowed = False
   577	
   578		if session_type == SESSION_VILLAGE:		# not allowed for static!
   579			return True
   580		if session_type == SESSION_SAVE:
   581			modify_allowed = True
   582	
   583		# update neighbour assist data
   584		if modify_allowed:
   585			_map = save["maps"][town_id]
   586			receivedAssists = _map["receivedAssists"]
   587			receivedAssists[assistant_id] = assists
   588			event_recruit_friend(save, assistant_id) # also fill slot for any active events
   589			buildings_recruit_friend(save, assistant_id)
   590			player_receive_potions(save, assistant_id)
   591	
   592			save_target_session(userid, save, session_type)
   593	
   594		return True
   595	
   596	def player_ask_potions(userid):
   597		save = session(userid)
   598		data = save["privateState"]["_potionReq"]
   599	
   600		ts_now = timestamp_now()
   601		if "ts" in data:
   602			ts_last = data["ts"]
   603			if abs(ts_last - ts_now) < 86400:
   604				return False
   605	
   606		data["ts"] = timestamp_now()
   607		data["f"] = []
   608	
   609		save_session(userid, False)
   610	
   611		return True
   612	
   613	def player_can_receive_potions(save):
   614		ts_now = timestamp_now()
   615		data = save["privateState"]["_potionReq"]
   616		if "ts" not in data:
   617			return False
   618		ts_last = data["ts"]
   619		if abs(ts_last - ts_now) < 86400:
   620			return True
   621	
   622		return False
   623	
   624	def player_receive_potions(save, assistant_id):
   625		ts_now = timestamp_now()
   626		data = save["privateState"]["_potionReq"]
   627		if "ts" not in data:
   628			return
   629		ts_last = data["ts"]
   630		if abs(ts_last - ts_now) >= 86400:
   631			return
   632		if assistant_id in data["f"]:
   633			return
   634	
   635		data["f"].append(assistant_id)
   636		save["privateState"]["potionsReceived"] += POTIONS_PER_FRIEND
   637		save["privateState"]["potion"] += POTIONS_PER_FRIEND
   638	
   639	def get_pvp_session(userid):
   640		if userid in __pvp_data:
   641			data = __pvp_data[userid]
   642			session_type = data["type"]
   643			if session_type == SESSION_ENEMY:
   644				return get_enemy_save(userid)
   645			elif session_type == SESSION_FRIEND:
   646				return get_friend_save(userid)
   647			elif session_type == SESSION_VILLAGE:
   648				return __villages[userid]
   649			else:
   650				return __saves[userid]
   651	
   652		return None
   653	
   654	def get_target_session(userid):
   655		result = get_pvp_session(userid)
   656		if not result:
   657			if userid in __villages:
   658				result = __villages[userid]
   659			elif userid in __saves:
   660				result = __saves[userid]
   661		return result
   662	
   663	def get_target_path(session_type):
   664		if session_type == SESSION_SAVE:
   665			return SAVES_DIR
   666		if session_type == SESSION_ENEMY:
   667			return ENEMIES_DIR
   668		if session_type == SESSION_FRIEND:
   669			return FRIENDS_DIR
   670	
   671		# not allowed for static!
   672		return None	
   673	
   674	def save_target_session(userid, save, session_type):
   675		path = get_target_path(session_type)
   676		if not path:
   677			return
   678	
   679		save_session_path(userid, save, path)
   680	
   681	def all_saves_userid():
   682		"Returns a list of the USERID of every saved village."
   683		return list(__saves.keys())
   684	
   685	def all_userid():
   686		"Returns a list of the USERID of every village."
   687		return list(__villages.keys()) + list(__saves.keys())
   688	
   689	def save_info(USERID, is_login = False):
   690		save = __saves[USERID]
   691		migrate_loaded_save(save)
   692		default_map = int(save["playerInfo"]["default_map"])
   693		last_ts = save["playerInfo"]["last_logged_in"]
   694	
   695		# don't know why but alerts aren't sending otherwise
   696		if is_login:
   697			if "_pvp_alert" in save["playerInfo"]:
   698				del save["playerInfo"]["_pvp_alert"]
   699				last_ts = 0
   700	
   701		return {
   702			"userid": str(save["playerInfo"]["pid"]), 
   703			"name": str(save["playerInfo"]["name"]), 
   704			"xp": save["maps"][default_map]["xp"], 
   705			"level": save["maps"][default_map]["level"],
   706			"last_logged_in": last_ts
   707		}
   708	
   709	def all_saves_info():
   710		saves_info = []
   711		for userid in __saves:
   712			saves_info.append(save_info(userid))
   713		return list(saves_info)
   714	
   715	def pvp_get_ranks():
   716		ranks = []
   717		for userid in all_saves_userid():
   718			info = session(userid)["playerInfo"]
   719			ranks.append({
   720				"img": info["pic"] if info["pic"] != "" else "/img/profile/default.jpg",
   721				"name": info["name"],
   722				"honor": info["honor_points"],
   723				"w": info["attacks_won"],
   724				"l": info["attacks_lost"]
   725			})
   726	
   727		ranks.sort(key=lambda x: x["honor"], reverse=True)
   728	
   729		return ranks
   730	
   731	def session(USERID: str):
   732		assert(isinstance(USERID, str))
   733		return __saves[USERID] if USERID in __saves else None
   734	
   735	def neighbor_session(USERID: str):
   736		assert(isinstance(USERID, str))
   737		if USERID in __pvp_data:
   738			return __pvp_data[USERID]
   739		if USERID in __saves:
   740			return __saves[USERID]
   741		if USERID in __villages:
   742			return __villages[USERID]
   743	
   744	def player_is_arthur(playerInfo):
   745		pid = playerInfo["pid"]
   746		if pid in arthur_ids:
   747			return True
   748		return False
   749	
   750	def fb_friends_str(USERID: str):
   751		friends = []
   752	
   753		# static villages
   754		for key in __villages:
   755			playerInfo = __villages[key]["playerInfo"]
   756			if player_is_arthur(playerInfo):
   757				continue
   758	
   759			friends.append(fb_friend_info(playerInfo))
   760	
```
# KOD: templates/ruffle.html (satır 90-150)
```
    90			<!-- EMBED GAME -->
    91			<object>
    92				<div id='ruffle'></div>
    93				<script>
    94					var ruffle = window.RufflePlayer.newest(),
    95					player = Object.assign(document.getElementById("ruffle").appendChild(ruffle.createPlayer()), {
    96						width: 760,
    97						height: 600,
    98						style: 'width: 760px; height: 600px; background-color: #669C2C;',
    99					});
   100					player.load({ // https://ruffle.rs/js-docs/master/interfaces/URLLoadOptions.html
   101						url: "http://{{SERVERIP}}:{{PORT}}/default01.static.socialpointgames.com/static/socialempires/flash/SELoader.swf?swftoload=http://{{SERVERIP}}:{{PORT}}/default01.static.socialpointgames.com/static/socialempires/flash/{{GAMEVERSION}}",
   102						backgroundColor: "#669C2C",
   103						allowScriptAccess: false,
   104						autoplay: true,
   105						
   106						parameters: 'spdebug=notnull&brk=0\
   107							&staticUrl=http://{{SERVERIP}}:{{PORT}}/default01.static.socialpointgames.com/static/socialempires/&brk=0\
   108							&dynamicUrl=http://{{SERVERIP}}:{{PORT}}/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/&brk=0\
   109							&skiphash12341=notnull&brk=0\
   110							&fb_sig_user={{save_info.userid}}&brk=0\
   111							&user_key=123456789&brk=0\
   112							&language=en&brk=0\
   113							&accessToken=AAABbZAm0wdMUBALsOrR0Ho68CLjaOT8SV3vftKg9mbo1zZColaW5FljRVaLxPGxXXnm1M98mTZCAttcQ4GHwvSyXfsyxYmvKMH8Hmn5iliSPnjvIsZA6&brk=0\
   114							&sex=m&brk=0\
   115							&lastLoggedIn={{save_info.last_logged_in}}&brk=0\
   116							&dailyBonus=0&brk=0\
   117							&friendsInfo={{friendsInfo | tojson}}&brk=0\
   118							&serverTime={{serverTime}}&brk=0\
   119							&forceSyncError=1&brk=0\
   120							&forceAttackReload=0&brk=0\
   121							&forceQuestReload=0&brk=0\
   122							&mantenimiento=N&brk=0\
   123							&fb_sig_friends=&brk=0\
   124							&debugResources=1&brk=0\
   125							&bookmarked=&brk=0\
   126							&publishActions=1&brk=0\
   127							&like=0&brk=0\
   128							&lastInviteSend=0&brk=0\
   129							&recentRequests=%7B%7D&brk=0\
   130							&goldmember=0&brk=0\
   131							&sp_ref_cat=unknown&brk=0\
   132							&daysSinceRegistration=0&brk=0\
   133							&push_time=30&brk=0\
   134							&gamecrosspromo=DCI&brk=0\
   135							&adVideo=0&brk=0\
   136							&timeZone=0&brk=0\
   137							&showInitialInvite=false&brk=0\
   138							&game_status=3024-lev&brk=0\
   139							{% if offers %}&offer_type=0&brk=0\
   140							&offerBuildingTracking=false&brk=0\
   141							&offerBuilding=false&brk=0\
   142							{% endif %}&squirrel=0&brk=0\
   143							&inviteTournament=0&brk=0\
   144							&canvasaddress=http%3A%2F%2F{{SERVERIP}}%3A{{PORT}}%2Fplay&brk=0'
   145						});
   146				</script>
   147			</object>
   148		</center>
   149		</body>
   150	</html>```
# KOD: op.py (satır 1360-1450, PvP komutları)
```
  1360			end_time += shield_duration
  1361		privateState["shieldEndTime"] = end_time
  1362	
  1363		# If you buy shields right to left, you can get 1d cooldown on all
  1364		# I don't care, this feature was broken to begin with so it will work like this
  1365		privateState["shieldCooldown"] = ts_now + shield_cooldown
  1366	
  1367		pvp_pool_modify(player)
  1368		
  1369		return True
  1370	
  1371	def cmd_pvp_get_enemy_new(player, cmd, args, gameversion, last_town_id):
  1372		# cost, searches_before_attack
  1373		cost = args[0]
  1374		searches = args[1]
  1375	
  1376		# USE LAST TOWN ID
  1377		town_id = last_town_id
  1378		_map = player["maps"][town_id]
  1379	
  1380		if not pay_map_currency(_map, "coins", cost):
  1381			return False
  1382	
  1383		return True
  1384	
  1385	def cmd_pvp_begin_attack_new(player, cmd, args, gameversion, last_town_id):
  1386		# timestamp
  1387		ts = args[0]
  1388	
  1389		return True
  1390	
  1391	def cmd_pvp_end_attack_new(player, cmd, args, gameversion, last_town_id):
  1392		# g, f, w, s, eid, uid, ulevel, ts, winner_id, voluntary_end, attack_is_reply, dmg > shield% limit, damage_pct, xp 
  1393		gold = args[0]
  1394		food = args[1]
  1395		wood = args[2]
  1396		stone = args[3]
  1397		enemy_id = args[4]
  1398		user_id = args[5]	# game sends the wrong thing here
  1399		user_level = args[6]
  1400		ts = args[7]
  1401		winner_id = args[8]
  1402		voluntary_end = args[9]
  1403		attack_is_reply = args[10] # revenge flag or what?
  1404		damage_is_over_shield_percentage = args[11] # damage (0-100) over some shield%
  1405		damage_pct = args[12] # (0-100) how much damage was done
  1406		xp = args[13]
  1407	
  1408		#if player["playerInfo"]["pid"] != user_id:
  1409		#	# what are you doing!?
  1410		#	return False
  1411	
  1412		# USE LAST TOWN ID
  1413		town_id = last_town_id
  1414		_map = player["maps"][town_id]
  1415	
  1416		add_map_currency(_map, "coins", gold)
  1417		add_map_currency(_map, "food", food)
  1418		add_map_currency(_map, "wood", wood)
  1419		add_map_currency(_map, "stone", stone)
  1420		add_map_currency(_map, "xp", xp)
  1421	
  1422		pvp_pool_modify(player)
  1423	
  1424		return True
  1425	
  1426	def cmd_pvp_end_attack(player, cmd, args, gameversion, last_town_id):
  1427		# data
  1428		data = json.loads(args[0])
  1429		
  1430		# data.townhall_gold -> int
  1431		# data.duration -> int
  1432		# data.attacker_units -> array [ id, entered, died, recovered ]
  1433		# data.attacker -> dict
  1434		#	race
  1435		#	level
  1436		#	world_id
  1437		#	name
  1438		#	map -> town_id
  1439		#	user_id -> player user id
  1440		# data.victim -> dict
  1441		#	pic -> image url
  1442		#	unitsToHide -> { index, life }
  1443		#	map -> town_id
  1444		#	level
  1445		#	resources -> { s, f, g, w, wood, gold, stone, food }
  1446		#	name
  1447		#	race
  1448		#	user_id -> enemy user id
  1449		# resources -> { x, s, f, w, g } -> the gained stuff
  1450		# resources_victim -> { g } -> idk?
```
# ÇALIŞTIRMA ÇIKTISI: 1.4.07 client SWF içindeki PvP/telemetry stringleri (zlib açılıp regex ile aranmış)
```
SocialEmpires1.4.07sec_fixed.swf 6186828 ['begin_attack_new', 'end_attack_new', 'get_enemy_new', 'pvp/web/app.php/pvp/attack/begin', 'pvp/web/app.php/pvp/attack/end', 'pvp/web/app.php/pvp/enemy', 'pvp/web/app.php/pvp/pool/add', 'pvp/web/app.php/pvp/pool/check', 'pvp/web/app.php/pvp/pool/del', 'report_error.php', 'sync_error_track.php', 'track_game_status.php']
```
