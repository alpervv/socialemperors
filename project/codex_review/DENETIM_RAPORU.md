## 1. Özet hüküm

**v5, uygulanabilir bir mimari taslağıdır; fakat “kodla ve ölçümle gerekçelendirilmiş mimari” olarak güvenilir değildir.** En ciddi hata, `command.php` HMAC doğrulamıyorken doğruladığının ileri sürülmesidir; ayrıca “her köy cevabı O(N) komşu listesi içerir” iddiası açıkça yanlıştır. GCP’de önerilen karma ALB yapısı mümkündür, ancak Redis’e geçiş, tutarlılık ve dağıtım ayrıntıları birkaç maddeyle geçiştirilecek kadar küçük işler değildir. İki öğrenci için 3–4 haftada makul sonuç, önce çalışan ve ölçülebilen daha küçük bir sistem kurmak; dört havuz, replica ve ek fonksiyonları ancak deney gerekçesi oluşursa eklemektir.

Denetim yalnızca verilen kod parçaları, metinler ve resmi web kaynaklarıyla yapıldı. Shell veya uygulama testi çalıştırılmadı. Belgedeki önceki test anlatımları bağımsız çalıştırma kanıtı sayılmadı.

## 2. Bulgular tablosu

Aşağıdaki “v5” referansları, mesajda verilen mimari belgenin bölümleridir.

| Önem | Bölüm | İddia | Sorun | Kanıt | Önerilen düzeltme |
|---|---|---|---|---|---|
| **Kritik** | §3, §8 | HMAC imzalı komut; bozuk HMAC’e 403 | `command.php`, ilk 64 karakteri `data_hash` değişkenine alıyor fakat karşılaştırmıyor. 403, `tries`/`CMDERR` veya komut başarısızlığından gelebilir; imza doğrulandığını göstermez. | [kod: server.py:669–691], [kod: server_hmac.py:15–18] | İmza doğrulaması eklenmeli. Aynı geçerli payload’ın yalnızca imzası bozularak test edilmeli; endpoint ve commit kaydedilmeli. |
| **Yüksek** | §2, §4, §8 | “State Redis’te olduğu için sorun değil”; HPA doğru araç | Ortak depolama, eşzamanlı read–modify–write işlemlerini kendiliğinden doğru yapmaz. PvP, komut ve komşu yardımı aynı kayıtları değiştirebiliyor. Paket kimliği, tekrar uygulamama, transaction kapsamı ve çakışma sonrası yeniden hesaplama tanımlanmamış. | [kod: command.py:210–218], [kod: sessions.py:503–564,566–592], [kod: op.py:1391–1424]; [doküman: Redis transactions](https://redis.io/docs/latest/develop/using-commands/transactions/) | Her iş akışının atomiklik sınırı ve idempotency anahtarı belirtilmeli. İki oyunculu işlemler ile HTTP tekrarları test edilmeden yatay ölçekleme doğru kabul edilmemeli. |
| **Yüksek** | §2, §6 | “Her köy cevabı bütün oyuncuların komşu listesini içerir” | Yanlış. Kendi köyü `neighbors()` çağırıyor; ziyaret, PvP rakibi ve quest cevapları `neighbors: []` döndürüyor. Üstelik `neighbors()` gövdesi verilen kesitte yok; kendi köyündeki listenin tam kapsamı da doğrulanamıyor. | [kod: get_player_info.py:10–25,29–43,71–89,92–108] | O(N) iddiası endpoint ve işlem bazında daraltılmalı; ziyaret yüküyle kendi köyünü yükleme aynı maliyet varsayımına bağlanmamalı. |
| **Yüksek** | §1–2 | command yazma ağırlıklı, village ayrı okuma profili | Bölme saf okuma/yazma ayrımı değil. Village havuzunda kayıt oluşturma ve potion isteği var; kendi köyünü okuma da reset işlemi çağırıyor. Komutlar arasında ping ve etkisiz işlemler bulunuyor. Trafik payları ölçülmemiş. | [kod: server.py:122–148,414–423], [kod: get_player_info.py:14–15], [kod: sessions.py:596–609], [kod: command.py:42–45], [kod: op.py:1385–1389] | “Farklı profil kanıtlandı” yerine “işlem türleri farklı; performans ayrımı hipotez” denmeli. Bölüm 3’teki değerlendirme uygulanmalı. |
| **Yüksek** | §1–2 | PvP seyrek ama pahalı; iki oyuncuya yazma ve kilit beklemesi | İki oyuncunun bellekte değiştirilmesi doğru; gösterilen akışta kilit yok. `WATCH/MULTI` de klasik kilit beklemesi değil, iyimser eşzamanlılık denetimidir. Seyreklik ve maliyet ölçülmemiş. | [kod: sessions.py:390–403,503–564]; [doküman: Redis transactions](https://redis.io/docs/latest/develop/using-commands/transactions/) | Mevcut davranışla hedef davranış ayrılmalı. “Kilit beklemesi” yerine tasarlanacak mekanizmaya göre transaction abort/retry ölçülmeli. |
| **Yüksek** | §3–5, §10 | Oyuncu başına yaklaşık 30 saniyede bir komut | §3 bunun sabit oran olmadığını söylerken Deney C yeniden sabit oran varsayıyor. `push_time=30`, tek başına istek sıklığını veya kuyruk boşaltma semantiğini kanıtlamaz. | [kod: templates/ruffle.html:133]; [belge: v5 §3, §5-C, §10] | Aktif oyun kaydından paket sıklığı, paket başına komut ve düşünme süreleri çıkarılmalı. Locust yükü bu ölçüme dayanmalı. |
| **Yüksek** | §5 | Deneyler mimarinin faydasını gösterecek | Havuzlar karşılaştırılırken toplam CPU/RAM bütçesinin sabit tutulacağı belirtilmiyor. Ayrık düzen daha fazla minimum pod alırsa “bölmenin faydası” yerine fazla kaynak ölçülür. Başlangıç verisi, shield temizliği, warm-up ve sıralama kontrolü yok. | [belge: v5 §5]; [kod: sessions.py:431–454,547–559]; [gereksinim: transkript, deney tasarımı] | Eşit kaynaklı karşılaştırma, tekrarlanabilir başlangıç snapshot’ı, warm-up ve koşu sırasının kontrolü eklenmeli. |
| **Yüksek** | §5 | Gecikme ve hata ölçülecek | **Kabul edilebilir gecikme ve hata eşikleri yok.** Hoca bunların ekip tarafından tanımlanmasını açıkça istiyor. HTTP 200 de başarı için yeterli değil: rakip bulunamaması gövdede hata olup 200 dönebiliyor. | [gereksinim: transkript, kabul edilebilir latency/error]; [kod: get_player_info.py:54–61], [kod: server.py:331] | İşlem bazında hedefler ve uygulama düzeyinde başarı kontrolleri konmalı; beklenen negatif testler normal hata oranından ayrılmalı. |
| **Yüksek** | §1, §8 | Asset’ler bucket’a taşınacak | Mevcut statik sunucu düz dosya sunmaktan fazlasını yapıyor: üç dosya adı eşlemesi ve eksik asset için dış CDN’den indirme var. Bucket’a kopyalama bunları kendiliğinden korumaz. | [kod: server.py:235–275] | Alias dosyaları, object path eşlemesi ve eksik asset envanteri hazırlanmalı. Tam oyun akışında asset 404 testi yapılmalı. |
| **Yüksek** | §1, §8 | Aynı alan adıyla cloud dağıtımı | Şablon hâlâ açıkça `http://SERVERIP:PORT` üretiyor. Yalnız `staticUrl` değiştirmek loader, `swftoload`, `dynamicUrl`, canvas ve avatar URL’lerini düzeltmez. HTTPS dağıtımında bu gerçek bir entegrasyon riski. | [kod: templates/ruffle.html:101,107–108,144], [kod: avatars.py:23–29], [kod: server_config.json:4–5] | Tek public origin tanımı bütün URL üretiminde kullanılmalı; bind adresi ayrılmalı. |
| **Yüksek** | §1–2, §8 | Elle ALB + standalone NEG kurulumu yeterince tanımlı | Seçim geçerli; fakat health check, readiness, firewall, Redis özel IP erişimi, servis kimliği ve F2 çağırma yetkileri eksik. Diyagramdaki oklar uygulanmış bağlantı değildir. | [doküman: standalone NEG kurulumu](https://docs.cloud.google.com/kubernetes-engine/docs/how-to/standalone-neg); [gereksinim: transkript, pod–VM/function bağlantıları]; [belge: v5 §8] | Asgari bağlantı ve kimlik matrisi, health endpoint’i ve yeniden üretilebilir kurulum adımları eklenmeli. |
| **Yüksek** | Phase 1 | Phase 1 raporu hazır | Partner adı/solo beyanı ve uygulamanın GitHub URL’si yok. Proje adı URL yerine geçmez. | [gereksinim: projectprompt.txt §Term Project Phase 1]; [belge: v5 tamamı] | İki bilgi eklenmeli. Yazılı teslim zamanı **18 Kasım 2026 22.00**; transkriptin sonundaki “17” esas alınmamalı. |
| **Orta** | §2 | RATE: pod başına saniyede en fazla X istek | RATE bir kapasite hedefidir; bütün backend’ler doluyken hedef aşılabilir. Sert kota veya aşırı yük reddetme mekanizması değildir. | [doküman: ALB request distribution](https://docs.cloud.google.com/load-balancing/docs/https/request-distribution) | “RATE kapasite hedefi” denmeli; gerekiyorsa ayrı admission/rate limiting tanımlanmalı. |
| **Orta** | §2, §6 | Her pakette 10–40 KB kayıt okunur, değiştirilir, yazılır; darboğaz DB yazması | Şimdiki `session()` bellek sözlüğünden referans döndürüyor. Başarılı paketin sonunda save çağrısı var; erken başarısızlıkta yok. Kayıt boyutu, save fonksiyonu ve DB darboğazı ölçümü verilmemiş. | [kod: sessions.py:731–733], [kod: command.py:210–218,222–227] | Mevcut bellek erişimi ile planlanan Redis GET/SET ayrılmalı. 10–40 KB ve darboğaz iddiası ölçüm bekleyen tahmin olarak işaretlenmeli. |
| **Orta** | §2, §4 | Redis primary + replica gerekli | Primary VM işlevsel. Replica gerekliliği ise okuma/yazma oranıyla desteklenmiyor. Başka oyunların %60 veya %90 yazma oranı bu uygulamanın oranı değildir. Replica yazma yükünü azaltmaz; asenkron kopya otomatik failover tasarımı da değildir. | [belge: v5 §2, §7]; [doküman: Redis replication](https://redis.io/docs/latest/operate/oss_and_stack/management/replication/) | Önce tek primary; replica Deney C’nin isteğe bağlı değişkeni olsun. İzin verilen staleness ve primary arızasından dönüş açıklansın. |
| **Orta** | §2, §8 | Ziyaretler salt okunur olarak replica’dan karşılanır | Bu, mevcut koddan çıkarılabilecek hazır bir garanti değil. Ziyaret akışı reset ve kaynak simülasyonu çağırıyor; bazı hedefler doğrudan ortak sözlük nesnesi olarak dönüyor. PvP rakip sonucu okuması ayrıca sonucu **silerek tüketiyor**. | [kod: get_player_info.py:29–33,71–79], [kod: sessions.py:414–420,464–483,639–661] | Read-only DTO/kopya davranışı tanımlanmalı. Tüketilen arama/paket state’i primary’de atomik okunup silinmeli. |
| **Orta** | §2, §10 | Prometheus/Grafana olmazsa veri ekran görüntüsüyle sınırlanır | Abartı. Hoca platformu zorunlu tutmuyor ve Cloud Monitoring ekran görüntülerini kabul ediyor. Locust zaten CSV üretir. GKE Standard 1.27+ yeni cluster’larda managed collection varsayılan açıktır. | [gereksinim: transkript, metrik platformu]; [doküman: Locust CSV](https://docs.locust.io/en/stable/configuration.html), [doküman: managed collection](https://docs.cloud.google.com/stackdriver/docs/managed-prometheus/setup-managed) | Tek toplama stratejisi seçilmeli. Ayrı monitoring node pool’u ve Grafana zorunluluk olarak sunulmamalı; retention/PVC ve scrape yükü açıklanmalı. |
| **Orta** | §1–3 | F1 trafiği sadece hata olunca oluşur; server bunları çöpe atıyor | Hata anında çağrıldığı kanıtlanmamış. `track_game_status` ve `sync_error_track` loglamadan 200 döner; fakat `report_error` ortak handler’da loglanır, HMAC kontrolünden sonra 404 döner. Üçü aynı mevcut davranışa sahip değil. | [kod: server.py:520–527,619–637,721–730,744–746]; [belge: v5 §3] | F1 gerçek telemetry olayı olarak doğrulanmalı. Locust’un ürettiği trafik “sentetik” diye ayrılmalı; endpoint yanıt sözleşmeleri korunmalı veya açıkça değiştirilmelidir. |
| **Orta** | §2 | F2, savaş sonucundan izinli ganimet hesaplayan gerekli ayrım | Gerekçe açıkça bileşen sayısını/bağlantı çeşidini artırmak. Ayrıca saldıranın kazancı `command.php` üzerinden ekleniyor; sadece pvp-svc’den çağrılan F2 bütün ganimet akışını doğrulayamaz. | [belge: v5 §2-F2]; [kod: op.py:1391–1422], [kod: server.py:389] | F2 kaldırılmalı veya yalnız açıkça tanımlanmış serverless karşılaştırma deneyi olmalı. “Doğrulama” adı altında otoriter savaş denetimi varmış izlenimi verilmemeli. |
| **Orta** | §2 | F3 her CSV’den p50/p95 üretir | Her CSV türü aynı veriyi içermez. Hata dosyası ve zaman pencereli istatistikler, bütün koşunun latency dağılımı değildir; yüzdeliklerin ortalaması bütün koşunun yüzdeliği olmaz. Çıktıların yeniden tetiklenmesi ve tekrar teslimler de tanımlanmamış. | [doküman: Locust CSV yapısı](https://docs.locust.io/en/stable/configuration.html), [doküman: idempotent functions](https://docs.cloud.google.com/run/docs/tips/functions-best-practices); [belge: v5 §2-F3] | Run manifest’i ve dosya türleri tanımlanmalı; özet percentiller korunmalı, yanlış yeniden hesaplanmamalı. Girdi/çıktı ayrımı ve generation bazlı tekrar kontrolü eklenmeli. |
| **Orta** | §2 | Locust MIG gerekli; kaldırılırsa ağ gecikmesi ölçüme karışır | Laptop’ın yetersizliği gösterilmemiş; başka bölgedeki MIG’de de ağ gecikmesi vardır. Tek homojen template içinde bir master ve diğer worker rollerinin atanması açıklanmamış. | [gereksinim: transkript, dağıtık Locust koşullu önerisi]; [belge: v5 §1–2] | Önce yük üreticinin CPU/ağ sınırı ölçülmeli. Gerekirse ayrı master + worker MIG kurulmalı; bölge sabitlenmeli ve açıklanmalı. |
| **Orta** | §3–4 | Honor diske yazılmıyor; Redis refactor’ıyla düzelir | Handler saldıranın honor’ını **ve kazanma/kaybetme sayaçlarını** değiştiriyor, yalnız kurbanı açıkça kaydediyor. Sonraki komut save’i saldıranı kalıcılaştırabilir; dolayısıyla “hiç yazılmaz” fazla kesin. Redis’e taşımak da eksik save’i otomatik düzeltmez. | [kod: sessions.py:535–545,564], [kod: command.py:218] | “Bu handler saldıranı açıkça kalıcılaştırmıyor” denmeli; işlem kapsamına saldıran ve kurban birlikte alınmalı. |
| **Düşük** | §2, §3 | PvP iki havuza dağılır; client path’leri sunucu desteğini gösterir | Anlatılan akış **üç havuza** yayılıyor: pvp, command ve village. Verilen SWF çıktısı string varlığını doğrular, çağrı sıklığını değil. `pool/add`, `pool/check`, `pool/del` için gösterilen server kodunda route yok. | [kod: server.py:319–389,545–586,653–688], [kod: command.py:174–177]; [sağlanan çalıştırma çıktısı: SWF string taraması] | Üç havuzlu sequence diagram eklenmeli. String varlığı, çalışan endpoint ve gözlenen trafik ayrı kanıt türleri sayılmalı. |
| **Düşük** | §2, başlık | Avatar geri çağrısı `avatars.py:25–29`; “denetlendi, bölüm 11” | Avatar satırları yalnız URL oluşturur; gerçek indirme `server.py` içindedir. Belgede bölüm 11 yok; başlıkta doğrulanabilir denetim kaydı bulunmuyor. | [kod: avatars.py:25–29], [kod: server.py:462–468,497–515]; [belge: v5 başlık, §1–10] | Kaynak satırı düzeltilmeli; olmayan denetim bölümüne atıf kaldırılmalı. |

**Doğrulanamayan ölçümler ve şüpheler**

Bunları yanlış ilan etmek için yeterli kanıt yok; ancak “doğrulanmış” kabul etmek için de yok:

- **2,32 MB config, gzip 170–180 KB, 8,6 ms CPU, yaklaşık 100 RPS tavan:** `get_game_config.py`, veri dosyaları ve benchmark çıktısı verilmemiş. `1 / 0,0086 ≈ 116` yalnız CPU servis süresinden çıkan idealize bir değerdir; GKE throughput ölçümü değildir. [kod: server.py:529–543]; [belge: v5 §3, §6]
- **Config’in Redis’e gitmemesi:** mevcut kodda Redis zaten yok. Gelecekte config yolunun Redis’ten bağımsız kalması bir tasarım hedefidir. Aynı image, mevcut `server.py` import yolunu kullanırsa config pod’u da startup’ta kayıt yükler. [kod: server.py:55–65]
- **Boot’ta bütün kayıtların yeniden yazılması:** boot’ta yükleme çağrısı doğrulandı; `load_saves` ve `save_session_path` gövdeleri verilen kesitte yok, toplu yeniden yazma doğrulanamadı. [kod: sessions.py:78–95]
- **Shop/darts/event için aynı seed ve TZ=UTC yeterliliği:** ilgili fonksiyonlar yok; doğrulanamadı.
- **1,3 GB, 4.825 asset; Ruffle’da konsol hatası olmaması; üç dakikalık ağ gözlemleri; 0.9.26b’de PvP path’i olmaması:** bağımsız çıktı/trace verilmedi; doğrulanamadı.
- **Araştırma tablosundaki tarihsel oranlar ve Ruffle CORS açıklaması:** tam makale/konuşma URL’leri verilmedi; bu denetimde doğrulanamadı. Başka sistemlerin oranları zaten bu sistemin yük profiline kanıt oluşturmaz.

**Fizibilite hükmü:** Dört uygulama havuzu, üç gözlem bileşeni, iki Redis VM, dağıtık Locust ve üç fonksiyonun tamamını kurup doğru deneylerle açıklamak, mevcut eksiklerle iki kişi için yüksek risklidir. En riskli üç iş:

1. **State ve işlem doğruluğu:** mutable Python nesnelerini Redis erişimlerine dönüştürmek; PvP/yardım/komut çakışmalarını ve tekrarları çözmek. [kod: sessions.py:503–592,731–733]
2. **Bulut entegrasyonu ve tekrar kurulum:** ALB/NEG health check’leri, public origin, asset eşlemeleri, IAM ve günlük silip kurma. [kod: server.py:235–275]; [doküman: standalone NEG](https://docs.cloud.google.com/kubernetes-engine/docs/how-to/standalone-neg)
3. **Geçerli yük ve deney verisi:** gerçek oyun sıklığını belirlemek, shield etkisini kontrol etmek, yük üreticiyi doyurmadan sistemi doyurmak. [kod: sessions.py:431–454,547–552]; [belge: v5 §5]

## 3. command-svc / village-svc bölmesi hakkında ayrı değerlendirme

**Teknik olarak yapılabilir; zorunlu veya kanıtlanmış bir optimizasyon olarak savunulamaz. Deney seçeneği olarak savunulabilir.**

| Soru | Değerlendirme |
|---|---|
| L7 ayrımı yapabilir mi? | **Evet.** `command.php` ile `get_player_info.php` ve diğer path’ler ayrıdır. |
| Köy/ziyaret/quest/rakip ayrımını L7 yapabilir mi? | Mevcut body tabanlı kullanımda **hayır**. `user` ve `map` uygulamada yorumlanıyor. |
| Komut türlerini URL map ayırabilir mi? | Mevcut protokolde hayır; `commands` JSON payload içinde. Bir pakette birden çok komut da bulunuyor. |
| Yük profilleri farklı mı? | İşlem yapıları farklı; fakat CPU, I/O, payload ve trafik payları ölçülmediği için bağımsız ölçekleme faydası kanıtlanmış değil. |
| Village kayıtlı oyuncu sayısıyla büyür mü? | Bazı yollar kesinlikle büyür: login listesi ve oyun sayfasındaki tüm ID listesinin oluşturulması. Bütün ziyaret cevapları için aynı iddia yanlış. |
| Ayrı deployment daha az bellek tüketir mi? | Aynı image ve aynı startup/import yolu kullanılıyorsa garanti yok; her havuz aynı uygulama modüllerini yükleyebilir. |

Kanıt: [kod: server.py:113–115,179–186,197–205,545–586,653–673], [kod: command.py:202–218], [kod: sessions.py:681–683,709–727]; [doküman: URL map eşleştirme alanları](https://docs.cloud.google.com/compute/docs/reference/rest/v1/urlMaps).

Burada gerçek bir hipotez var: **login dalgasının sayfa oluşturma ve serialization maliyeti, devam eden komutların kuyruk süresini artırabilir.** Fakat “command eşzamanlı oyuncuyla, village kayıtlı oyuncuyla büyür” şeklindeki karşıtlık yanıltıcıdır. Village yükü de istek sıklığına bağlıdır; command yükü de kayıt büyüklüğüne, paket içeriğine ve paylaşılan Redis kapasitesine bağlıdır.

Ayrı deployment’lar ortak Redis darboğazını ortadan kaldırmaz. I/O bekleyen command worker’larında CPU düşük kalırsa yalnız CPU tabanlı HPA da yeterli sinyal vermeyebilir. “Doğru araç HPA” sonucu, darboğazı bulmadan söylenmiştir.

**Önerilen değerlendirme sırası:**

1. Redis’e taşınmış tek game-api ile doğru çalışan temel sürüm.
2. Aynı toplam CPU/RAM bütçesiyle command/village karşılaştırması.
3. Route bazında p95, CPU süresi, Redis süresi ve kuyruk davranışı.
4. Anlamlı ve tekrarlanabilir fark yoksa birleşik sürümün korunması.

Diğer bileşenler için hüküm:

| Bileşen | Gerekçe hükmü |
|---|---|
| **config-svc** | Ayrım adayları arasında daha güçlü: farklı endpoint ve potansiyel büyük serialization işi. Ancak boyut/CPU ölçümleri yeniden üretilebilmeli. Önce cache, serialization ve gzip etkisi değerlendirilmelidir. Config’in komut kodunda kullanılması, HTTP sunumunun mutlaka ayrı havuz gerektirdiğini göstermez. |
| **pvp-svc** | Ayrı protokol path’i gerçek; bağımsız servis sınırı zayıf. Aynı savaş command ve village yollarını da kullanıyor. İşlem doğruluğu, servis sayısından önce gelir. |
| **Redis primary** | Paylaşılan state için işlevsel ve VM gereksinimine uygun. “Mutlaka Redis” sonucu çıkmaz; zorunlu olan süreçler arasında tutarlı state yönetimidir. |
| **Redis replica** | Varsayılan mimari için kanıt yetersiz; deney değişkeni olarak anlamlı. |
| **Prometheus / Grafana** | Kullanışlı fakat zorunlu değil. İkisi ve ayrı node pool birlikte otomatik olarak gerekçelenmiş sayılmaz. |
| **redis-exporter** | Redis darboğazı hipotezini sınamak için yerinde. Komut/sn yanında işlem gecikmesi, retry ve replication lag de gerekir. |
| **F1** | Gerçek client trafiği doğrulanırsa anlamlı telemetry ayrımı. Şimdilik sentetik gösterim ağırlıklı. |
| **F2** | Gereksiz ayrım. Belgenin kendisi de bağlantı çeşidi göstermek için eklendiğini kabul ediyor. |
| **F3** | Deney sonuçlarını otomatik işleyen makul serverless görevi. Oyunun parçası olmaması tek başına gereksinim ihlali değil. |
| **Locust MIG** | Yük üretim kapasitesi yetmiyorsa anlamlı; baştan üç VM gerekliliği kanıtlanmamış. |
| **Backup CronJob** | Yedekleme amacı işlevsel; “Deployment dışı iş tipi olsun” gerekçe değil. Restore gösterimi ve retention gerekir. |
| **GCS + ALB** | Statik asset ve ortak origin için makul. CDN’nin faydası trafik/cache ölçümüyle gösterilmelidir. |

Bu hükümler [gereksinim: PDF §Scope & Requirements] ve [gereksinim: transkript, darboğaz bulma ve gereksiz mikroservisleşme tartışması] ile uyumludur. Gereksinimlerde dört uygulama havuzu, üç fonksiyon, Redis replica, Grafana veya MIG sayısı şartı yoktur.

## 4. Gereksinim izlenebilirliği

“Karşılanan” burada **belgede karşılığı var** demektir; cloud’da uygulanıp çalıştığı doğrulanmış değildir.

| Gereksinim | Durum | Belgede karşılığı / açık |
|---|---|---|
| Partner adı veya solo çalışma | **Eksik** | Hiç belirtilmemiş. [gereksinim: Phase 1] |
| Uygulama GitHub URL’si | **Eksik** | Proje adı var, URL yok. [gereksinim: Phase 1] |
| Tentative diagram + açıklama | **Karşılanan** | §1–2; hatalar bulgular tablosunda. [gereksinim: Phase 1] |
| GCP kullanımı | **Karşılanan** | GKE, Compute Engine, GCS ve Functions. [gereksinim: PDF §Cloud Platform & Budget Constraints] |
| Ölçeklenebilir Kubernetes workloads | **Kısmen** | Deployment/HPA planı var; resource requests, health/readiness ve node autoscaling ayrıntıları yok. [gereksinim: PDF §Scope & Requirements] |
| Managed Kubernetes, Autopilot kullanmama | **Karşılanan** | GKE Standard zonal. [gereksinim: transkript, Kubernetes modu] |
| İşlevsel VM entegrasyonu | **Karşılanan** | Redis primary gerçek iş yapıyor; replica gereklilik değil. [gereksinim: PDF §Scope & Requirements] |
| Google Cloud Functions kullanımı | **Kısmen** | F1/F3 işlevleri tanımlı; uygulama ve tetikleme kanıtı yok. F2’nin zayıflığı bu şartı güçlendirmez. [gereksinim: PDF §Scope & Requirements] |
| Cloud tasarımının özgün olması | **Doğrulanamadı** | Özgünlük/provenans bu malzemeden değerlendirilemez. [gereksinim: PDF §Scope & Requirements] |
| Locust ile gerçekçi kullanıcı davranışı | **Kısmen** | Login/PvP akış fikri var; aktif oyun ölçümü, oranlar, payload’lar, düşünme süreleri yok. [gereksinim: PDF §Performance Evaluation] |
| Bağımsız ve bağımlı değişkenler | **Karşılanan** | §5 iyi bir başlangıç listesi içeriyor. [gereksinim: PDF §Performance Evaluation] |
| Ön deneylerden sonra önemli altküme seçme | **Kısmen** | Altı deney ailesi var; eleme/seçim ölçütü yok. [gereksinim: transkript, parametre seçimi] |
| Latency, throughput, CPU/RAM, error rate | **Karşılanan** | §5’te listelenmiş; toplanmış veri sunulmamış. [gereksinim: PDF §Performance Evaluation] |
| Kabul edilebilir latency/error eşikleri | **Eksik** | Sayısal hedef ve başarı koşulu yok. [gereksinim: transkript, kabul kriterleri] |
| Yük üretici konumu ve ağ etkisini açıklama | **Kısmen** | Başka bölge seçimi var; bölge ve kontrollü karşılaştırma yok. [gereksinim: transkript, Locust konumu] |
| Zaman grafikleri yanında parametre–performans grafikleri | **Kısmen** | Deneyler buna uygun; hangi grafik ve toplulaştırmanın üretileceği açık değil. [gereksinim: transkript, beklenen grafikler] |
| Darboğazı bulma ve sonuçları açıklama | **Kısmen** | Hipotezler var; bazıları ölçüm gibi sunulmuş. [gereksinim: PDF §Technical Report; transkript] |
| Adım adım deployment | **Eksik** | §8 değişiklik listesi; kurulum prosedürü değil. Final teslim beklentisidir. [gereksinim: PDF §Technical Report Requirements] |
| Locust parametre konfigürasyonları | **Eksik** | Kullanıcı seviyeleri, spawn rate, warm-up ve koşu matrisi yok. [gereksinim: PDF §Technical Report Requirements] |
| Görselleştirilmiş sonuçlar ve yorum | **Henüz eksik** | Phase 1 için beklenmeyebilir; final kapsamına açıkça alınmalı. [gereksinim: PDF §Technical Report Requirements] |
| Çalışan GCP sistemi | **Doğrulanamadı** | Yerel çalışma iddiası cloud dağıtım kanıtı değil. [gereksinim: PDF §Project Deliverables] |
| GitHub: kaynak, manifests/scripts, Locust, README | **Kısmen** | Kod parçaları var; URL, manifests, test scriptleri ve README yok. [gereksinim: PDF §Project Deliverables] |
| Ham deney verisinin GitHub’da bulunması | **Karşılanan — plan** | §5’te açıkça taahhüt edilmiş. [gereksinim: transkript, veri ve tekrarlanabilirlik] |
| En fazla iki dakikalık demo | **Kısmen** | Dashboard/video düşünülmüş; süre ve gösterim akışı yok. [gereksinim: PDF §Project Deliverables] |
| İki öğrencinin de sistemi açıklayabilmesi | **Eksik — hazırlık planı** | Sorumluluk paylaşımı ve ortak prova yok. [gereksinim: transkript, sunum ve bireysel sorular] |
| Değerlendirme için yeniden açılabilir kurulum | **Kısmen** | Kapatma sözü var, tekrar ayağa kaldırma prosedürü yok. [gereksinim: transkript, hibernate ve repeatability] |
| Terraform | **Opsiyonel; eksiklik değil** | Kullanılmaması zorunlu şart ihlali değildir. [gereksinim: PDF §Bonus Challenge] |

Prometheus, Grafana, monitoring node pool, üç Cloud Function, replica ve Locust MIG **zorunlu gereksinim değildir**. Hoca özellikle ölçüm, darboğaz açıklaması ve tekrar üretilebilirliği öne çıkarıyor.

## 5. Doğrulanan iddialar

- **Karma ALB yapısı mümkündür:** global external ALB URL map’i backend bucket ve ayrı backend service’lere yönlendirebilir; pod zonal NEG’leriyle serverless NEG aynı URL alanında kullanılabilir. Serverless NEG başka NEG türüyle **aynı backend service** içine karıştırılamaz. [doküman: URL maps](https://docs.cloud.google.com/load-balancing/docs/url-map-concepts), [doküman: serverless NEG](https://docs.cloud.google.com/load-balancing/docs/negs/serverless-neg-concepts)
- **Cloud Functions 2nd gen LB arkasına konabilir:** alttaki Cloud Run servisini hedefleyen serverless NEG yolu desteklenir. [doküman: serverless LB kurulumu](https://docs.cloud.google.com/load-balancing/docs/https/setup-global-ext-https-serverless)
- **Zonal pod NEG için RATE kullanılabilir; UTILIZATION uygun değildir.** Ancak RATE sert üst sınır değildir. [doküman: backend ekleme seçenekleri](https://docs.cloud.google.com/sdk/gcloud/reference/compute/backend-services/add-backend)
- **URL map POST body alanına göre yönlendirme sunmaz.** Path/header/query eşleştirmesi, form body’sini veya içindeki JSON komutlarını ayrıştırmak değildir. [doküman: URL map API](https://docs.cloud.google.com/compute/docs/reference/rest/v1/urlMaps)
- **Standalone NEG seçimi savunulabilir.** GKE Ingress/Gateway controller desteği ile alttaki ALB’nin bütün backend yetenekleri aynı değildir. Resmi karşılaştırmada bucket/serverless gibi karma backend’ler kullanıcı tarafından yönetilen LB tarafında desteklenir; Gateway sırf daha yeni diye bu tasarımın doğrudan alternatifi değildir. [doküman: GKE seçenek karşılaştırması](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/choose-mc-lb-api), [doküman: ALB GKE desteği](https://docs.cloud.google.com/load-balancing/docs/https)
- **Process-local oyun state’i vardır:** saves, PvP havuzu, arama sonucu, aktif saldırı ve paket state’i modül değişkenlerindedir. Sticky session başka oyuncuya yazmayı ve farklı worker kopyalarını çözmez. [kod: sessions.py:25–30,51–55,64–65,503–592]
- **Secret key yalnız `__main__` altında atanıyor.** Gunicorn import yoluna geçerken ortak ve güvenli yapılandırma gerekir. [kod: server.py:795–800]
- **PvP’ye ait ayrı server route’ları ve komut türleri vardır.** Verilen SWF çıktısı da 1.4.07 içinde bu string’lerin varlığını destekler; runtime kullanım sıklığını desteklemez. [kod: server.py:319–389], [kod: command.py:174–177]; [sağlanan çalıştırma çıktısı: SWF taraması]
- **Bazı endpoint’lerde HMAC gerçekten kontrol ediliyor:** PvP ve `get_up_data.php` bunlara dahildir. Hata, bunu `command.php` için de geçerli saymaktır. [kod: server.py:288–294,327–329,342–355,374–387]
- **O(N) işler gerçekten vardır:** login listesindeki bütün saves taraması ve oyun sayfasındaki bütün ID listesinin oluşturulması. Ranking ayrıca sıralama yaptığı için genel durumda O(N log N) maliyeti taşır. [kod: sessions.py:681–683,709–729], [kod: server.py:113–115,179,197]
- **`get_up_data.php` yaklaşık 10 saniye bekleyebilir.** Döngü 0,1 saniyelik beklemeler içerir; tam worker etkisi seçilecek sunucu modeline bağlıdır. [kod: server.py:296–306]