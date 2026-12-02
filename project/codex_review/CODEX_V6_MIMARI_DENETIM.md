# Social Empires V6 — Mimari ve darboğaz denetimi

İncelenen belge: `/home/ibrahimnfy/Desktop/cmpe 48a/socialempires_tasarim/SocialEmpires_Cloud_Taslak.html`, **V6**.

İnceleme kopyası: `calisma/karsilastirma/latest_user_requested.html`.
SHA256: `9ab356c5aa8f15589e239baadadc794e5549ec44f8eb955c46cac43c9381f02c`.
Bu rapor söz konusu anlık kopyaya aittir; daha sonraki değişiklikler ayrıca incelenmelidir. [çalıştırıldı: HTML okuma ve SHA256 hesaplama]

Kod kaynağı: bu çalışma alanındaki bağımsız `repo/` klonu, `nerroth-rewrite`, commit `54df29e1bc5905c72a55a5fd0dda449e7a419019`. GCP kurulumu, Redis refactor'ı veya bulut yük testi bu denetimde çalıştırılmadı. [çalıştırıldı: önceki bağımsız klon ve yerel doğrulama kayıtları] [varsayım]

## Karar

**V6, ders projesi için savunulabilir bir hedef mimari. Yeni servis eklemeyi önermiyorum. Ancak uygulamaya geçmeden config tutarlılığı ve Redis transaction sınırları netleştirilmeli. Dört havuzun performans kazancı ölçülmüş sonuç değil, deney hipotezi olarak kalmalı.** [varsayım]

Aynı image'dan çıkan command/village/config/pvp Deployment'ları, veri sahipliği ayrılmış dört bağımsız mikroservis olarak sunulmamalı. Bunlar aynı uygulamanın farklı istek türlerine hizmet veren, bağımsız ölçeklenebilen iş yükü havuzlarıdır. Aynı image kullanmaları bu ayrımı anlamsız yapmaz; farklı yükleri ayırmanın etkisini Deney A sınayabilir. [kod: calisma/karsilastirma/latest_user_requested.html:237–244] [varsayım]

Hocanın beklentisi azami servis sayısı değil; ölçeklenebilir Kubernetes, işlevsel VM, Cloud Functions ve sistemin davranışını açıklayan performans değerlendirmesidir. Monolith'in bazı durumlarda daha verimli olabileceği transkriptte açıkça tartışılıyor. [gereksinim: girdiler/CMPE 48A Term Project.pdf, Scope & Requirements ve Performance Evaluation; girdiler/projectprompt.txt:29,209]

## Güçlü kararlar

- F2'nin kaldırılması, opsiyonel Redis replica/Grafana ve ayrı monitoring node pool'unun çıkarılması kapsamı sadeleştirmiş. Bunları yeniden zorunlu bileşen yapmayı önermiyorum. [kod: calisma/karsilastirma/latest_user_requested.html:245–260] [varsayım]
- Tek havuz ve ayrılmış havuzların **eşit toplam CPU/RAM** ile karşılaştırılması doğru araştırma sorusu. Aynı kaynakla daha düşük gecikme sağlanmaması da geçerli bir sonuç. [kod: calisma/karsilastirma/latest_user_requested.html:237; bölüm 5] [gereksinim: girdiler/projectprompt.txt:209]
- Önce tek game Deployment + ortak state'i doğru çalıştırıp sonra route havuzlarına geçmek uygun kurulum sırası. [kod: calisma/karsilastirma/latest_user_requested.html, bölüm 8] [varsayım]
- Kullanıcı sayısı ile kayıtlı oyuncu sayısını ayrı deney değişkenleri yapmak önemli: kodun bazı yolları bütün kayıtlı oyuncuları dolaşıyor. [kod: repo/sessions.py:786–809]
- Redis replica'nın yalnız yan etkisiz okumalara ayrılması önceki sürüme göre daha dikkatli bir sınır. [kod: calisma/karsilastirma/latest_user_requested.html:246] [varsayım]

## Öncelik 1 — Uygulama öncesi çözülmesi gerekenler

### V6-01: Config havuzunun ayrılması, config sürümü ayrışması yaratabilir

Mevcut kodda `config_refresh(timestamp_now())` çağrısı config endpoint'inde. Game config ayrıca süreç belleğinde tutuluyor; diğer süreçlerin otomatik olarak bu yenilemeyi görmesini sağlayan bir mekanizma mevcut kodda yok. PvP hesapları da yerel config'i okuyor. [kod: repo/server.py:529–543; repo/get_game_config.py:16–20,128–132,369–370; repo/sessions.py:530–533]

**Yerel deney:** Aynı başlangıç config'inden fork edilen iki süreçten yalnız birinde yenileme zamanı sınırında `config_refresh` çağrıldı. Yenilenen sürecin expiry değeri `2026-11-19`, yenilenmeyenin `2026-11-17` kaldı; SHA256'ları farklılaştı. Bu, simüle edilen zaman sınırında yapılan süreç izolasyonu deneyidir; GCP veya Redis testi değildir. [çalıştırıldı: calisma/karsilastirma/config_split_probe.py]

**Öneri:** Config için açık bir epoch/version protokolü tanımlayın. Bütün havuzların aynı immutable snapshot'ı kullanması veya her işleyicinin tutarlı yenileme yapması sağlanmalı. `TZ=UTC` ve aynı seed, yenileme çağrısının farklı süreçlerde farklı zamanlarda gerçekleşmesini çözmez. Config pod'unun Redis'e bağlanmaması hedefi bu doğruluk koşulundan bağımsız değerlendirilmeli. [varsayım]

**Kontrol:** Zaman sınırından önce/sonra config, command ve PvP süreçlerinin config hash'lerini karşılaştırın; rollout sırasında farklı sürümlerin davranışını da sınayın. [varsayım]

### V6-02: Global honor ZSET'ini WATCH etmek gereksiz genel çakışma yaratabilir

V6 transaction tablosunda saldırı bitişi için iki oyuncu kaydına ek olarak `honor ZSET` izlenen key'ler arasında. Redis WATCH, key'in herhangi bir değişiminde koşullu EXEC'i iptal eder. Böyle uygulanırsa farklı oyuncu çiftlerinin bağımsız saldırıları aynı global sıralama key'i nedeniyle birbirini iptal ettirebilir. Bu sonuç, tablodaki WATCH kapsamının uygulanacağı varsayımına dayanır; Redis implementasyonu henüz görülmedi. [kod: calisma/karsilastirma/latest_user_requested.html:289] [doküman: https://redis.io/docs/latest/develop/using-commands/transactions/] [varsayım]

**Öneri:** Gerçek okuma bağımlılıklarını WATCH edin. Yeni skor oyuncu kaydından hesaplanıyorsa oyuncu kayıtlarını izleyip `ZADD` güncellemesini aynı `MULTI/EXEC` içine almak, bütün ranking key'ini WATCH etmekten daha uygun adaydır. `player:<uid>` özetleri ve diğer indekslerin güncellenmesi de ilgili kayıtla aynı commit içinde olmalı. [varsayım]

**Kontrol:** Ayrık oyuncu çiftleriyle ve aynı mağdura yönelen saldırılarla iki ayrı koşu yapın. İşlem başına retry sayısı, abort oranı ve başarılı commit/s ölçün. Ayrık çiftlerde yüksek abort varsa global key kapsamını araştırın. [varsayım]

### V6-03: GETDEL ile tüketme, retry ile birlikte atomik olmalı

V6, aktif saldırı/arama/paket verisini `GETDEL` ile tüketmeyi öneriyor. Mevcut saldırı bitiş kodu aktif saldırı bilgisini oyuncu güncellemeleri tamamlanmadan tüketiyor. GETDEL transaction dışında yapılır ve sonraki EXEC abort olursa, retry için gerekli veri kaybedilmiş olur. [kod: repo/sessions.py:397–403,526–562; calisma/karsilastirma/latest_user_requested.html:289–291] [varsayım]

**Öneri:** İlgili geçici key'i okuyup doğrulayın; silmeyi ve oyuncu güncellemelerini aynı başarılı commit'e bağlayın. `WATCH → GET → hesaplama → MULTI(güncellemeler + DEL) → EXEC` buna bir adaydır. Bağımsız bir endpoint yalnız mesaj tüketiyorsa GETDEL tek başına uygun olabilir; bu iki durum birbirine karıştırılmamalı. Retry sayısı sınırlı ve ölçülebilir olmalı. [varsayım]

## Öncelik 2 — Yük altında beklenen darboğazlar

Aşağıdaki sıralama kesin kapasite tahmini değildir. Hangi noktanın önce doyacağı iş yüküne bağlıdır. [varsayım]

| Yük şekli | Şüpheli nokta | Kanıt ve ölçüm |
|---|---|---|
| Çok kayıtlı oyuncu + giriş dalgası | Village CPU'su, yanıt üretimi, Redis erişimlerinin sayısı | `neighbors()` bütün oyuncuları dolaşıyor; sosyal bina hazırlığı tekrar çağırabiliyor. Kayıtlı oyuncu N ve ilgili sosyal bina B arttıkça komşu tarama işi kabaca `(B+1)×N` ölçeğinde büyüyebilir. Bu yolun toplam süresini ayrıca ölçün. [kod: repo/sessions.py:786–809; repo/engine.py:1032–1042; repo/version.py:553–567] [varsayım] |
| Yoğun giriş/yeniden bağlanma | Config CPU ve ağ aktarımı | Yerel config yanıtı 2.322.560 bayt ölçüldü. Gzip/cache ve ayrı havuzun katkısını ayrı deney faktörleri yapın; yerel CPU ölçümünü GKE RPS tavanı olarak kullanmayın. [çalıştırıldı: calisma/http-results.json; calisma/cpu-results.log] [varsayım] |
| Yoğun oyun komutları | Tam JSON kayıt işleme, bağlantı bekleme, veri aktarımı | Komut paketi aynı oyuncu state'ini değiştirip kaydediyor. Redis'e geçiş tüm JSON'u işleme maliyetini kendiliğinden kaldırmaz. Uygulama CPU, encode/decode süresi, connection-pool bekleme ve Redis komut sürelerini ayırın. [kod: repo/command.py:202–223; repo/sessions.py:848–864] [varsayım] |
| Aynı oyunculara saldırı/yardım | Transaction çakışması ve retry | Birden fazla iş akışı aynı kayıtlara yazıyor. Başarılı RPS ile toplam deneme RPS'sini ayrı ölçün; düşük CPU yüksek latency'yi dışlamaz. [kod: repo/sessions.py:503–592] [varsayım] |
| Bekleyen birim paketi istekleri | Village havuzunda worker dolması | `get_up_data` yaklaşık 10 saniyelik bekleme döngüsüne sahip. Flask WSGI async view'larında istek yine worker tutar. Worker doluluğu, kuyruk ve CPU birlikte izlenmeli. [kod: repo/server.py:296–306] [doküman: https://flask.palletsprojects.com/en/stable/async-await/] |
| Çok pod/worker | Ortak Redis ve bağlantı sayısı | Dört havuzun ölçeklenmesi aynı primary üzerindeki toplam yükü artırır. HPA min/max ve worker sayısıyla birlikte toplam connection pool bütçesi tanımlanmalı. Daha fazla podun her durumda iyileştirme sağlayacağı varsayılmamalı. [kod: calisma/karsilastirma/latest_user_requested.html, bölümler 1–3] [varsayım] |

**İlk pilot önerisi:** Sabit kaynakla önce giriş dalgası ve kayıtlı oyuncu sayısını; sonra ayrık oyuncularla komut yükünü; ardından aynı oyunculara yoğunlaşan saldırı/yardım yükünü deneyin. Son aşamada havuz sayısını değiştirin. Böylece kodun ölçeklenmeyen işi ile havuz ayırmanın etkisi birbirine karışmaz. [varsayım]

## Ölçüm ve işletim açısından eksik kalan ayrıntılar

1. **HPA, Redis darboğazını çözmez.** CPU bekleyen iş yükünde yanıltıcı olabilir; RPS de tek başına bekleme/kuyruk sorununu açıklamaz. V6'nın RPS tabanlı HPA fikri için metrik kaynağı, Kubernetes'e aktarımı ve hedef eşiği tanımlanmalı. [kod: calisma/karsilastirma/latest_user_requested.html:241; bölüm 5] [varsayım]
2. **Abort/retry metriği açıkça uygulamada üretilmeli.** Seçilecek redis-exporter'ın bu metriği otomatik sağladığı doğrulanmadı. İş akışı bazlı sayaç ve histogramlar tanımlayın. [varsayım]
3. **Tek Redis primary bir arıza noktasıdır.** Bu ders bütçesi için kabul edilebilir bir tercih; performans darboğazı olacağı anlamına gelmez. Opsiyonel read replica için otomatik failover tasarlanmamışsa HA iddiası kurulmasın. Restart/restore ve kabul edilen veri kaybı hedefi yazılsın. [kod: calisma/karsilastirma/latest_user_requested.html, bölümler 1–4] [varsayım]
4. **Idempotency ile exactly-once aynı kapsam değildir.** Tam exactly-once garantisini kapsam dışında tutmak makul. Ancak transaction atomikliği, commit sonrası HTTP cevabı kaybolup istemci yeniden gönderdiğinde yinelenen etkiyi engellemez. İstemcinin `tries` mekanizması bunun kanıtı değildir. En azından tekrar gönderme testi yapılmalı ve sınır raporlanmalı; tüm sisteme exactly-once altyapısı talep etmiyorum. [kod: repo/server.py:675–690; repo/command.py:202–218; calisma/karsilastirma/latest_user_requested.html:293] [varsayım]
5. **PvP'nin üç HTTP yolu tek bir transaction değildir.** Saldıranın ganimeti `end_attack_new` komutuyla, kurban/honor değişiklikleri PvP handler'ında işleniyor. Tek handler'ın atomik yapılması bütün saldırı protokolünü atomik yapmaz. Gerçek istemci akışındaki sıra ve kısmi başarısızlık davranışı ölçülmeli. [kod: repo/op.py:1391–1424; repo/sessions.py:503–564] [varsayım]
6. **F3'te prefix ayrımı tek başına tetikleyici filtresi kanıtı değil.** Direct Cloud Storage Eventarc örneği event type/bucket filtreleri kullanıyor; standart event filtrelerinde wildcard/regex desteklenmiyor. `raw/` dışındakileri handler başında reddetme ya da input/output için ayrı bucket kullanma koşulu açıkça yazılsın. Desteklenen başka bir prefix filtre mekanizması seçilecekse tam konfigürasyonu gösterilsin. [doküman: https://docs.cloud.google.com/eventarc/standard/docs/run/route-trigger-cloud-storage] [varsayım]
7. **Cloud Monitoring yalnız ekran görüntüsüne mahkûm değil.** API ham zaman serilerini döndürebiliyor. Managed Prometheus seçimi bu yanlış karşılaştırmaya değil ihtiyaç duyulan metriklere ve çözünürlüğe dayandırılmalı. [doküman: https://docs.cloud.google.com/monitoring/api/ref_v3/rest/v3/projects.timeSeries/list]

## Önceki Codex tasarımıyla karşılaştırma

| Boyut | Değerlendirme |
|---|---|
| Araştırma sorusu | V6'nın tek/çok havuz deneyi, benim ilk tasarımımdaki API replica/DB kapasitesi deneyinden daha doğrudan monolith tartışmasını sınar. [varsayım] |
| State doğruluğu | Benim PostgreSQL planım transaction/replay/config snapshot sınırlarını daha ayrıntılı ele alıyordu. Bu, PostgreSQL'in bu oyun için ölçülmüş şekilde Redis'ten üstün olduğu anlamına gelmez; Redis'le de doğru uygulanabilir. [varsayım] |
| Container rolleri | İlk tasarımım API + asset rollerini ayırıyordu. V6 oyun trafiğinin kendi içinde daha öğretici bir ölçekleme deneyi sunuyor; karşılığında daha fazla Deployment ve kapasite ayarı getiriyor. [varsayım] |
| Serverless | Benim periyodik leaderboard pipeline'ım yeni exporter ve freshness davranışı ekliyordu. V6'nın F3 deney sonucu işleme fonksiyonu daha kolay savunulabilir; fakat oyunun değil deney altyapısının parçası olarak açıkça sunulmalı. [varsayım] |
| Uygulama tercihi | V6'nın sadeleşmiş hâliyle ilerlenebilir. Ek mikroservis veya ikinci veri tabanı önermiyorum. Öncelik transaction/config doğruluğu ve pilot ölçüm. [varsayım] |

## Doğrulama sınırları ve izleme

- V4, başlangıç V5, sonraki V5 arşivi ve son V6 okundu. Claude'un kaynak dosyaları değiştirilmedi; bu rapor ayrı dosyadır. [çalıştırıldı: calisma/karsilastirma/ anlık kopyaları]
- Config ayrışması kontrollü yerel deneyle yeniden gösterildi. V6'nın Redis transaction uygulaması henüz çalıştırılmış değil. [çalıştırıldı: config_split_probe.py] [varsayım]
- İlk dört planlı tarama: 22:03 değişiklik yok; 22:08 değişiklik yok; 22:13 V5 arşivi eklendi; 22:18 ana HTML V6 olarak değişti. Ayrıntılar `calisma/izleme/scan-*.json` ve `review-*.json` altında. [çalıştırıldı]
- Beş dakikalık arka plan süreci dosya envanteri ve metin farklarını kaydeder. Teknik değerlendirme bu konuşmada yapılıyor; izleyici tek başına mimari doğruluk kararı veren bir araç değildir. [kod: calisma/izleme/watch.py]
