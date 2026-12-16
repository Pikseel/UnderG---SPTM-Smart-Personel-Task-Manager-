# SDD — Son yapılacak işler

Güncelleme: 17 Aralık 2026 — hocanın paylaşılan ödev yönergesi ve şablonu kontrol edildi.

Abdullah Sağlam'a ait 2, 4, 5 ve 6. bölümlerin yazımı ve teknik incelemesi tamamlandı. Güncel Word ve PDF üretildi; belge kapsam kontrolleri geçti. Aşağıdaki kutular, henüz kapanmamış ortak tasarım ve teslim adımlarını gösterir.

Kaynaklar: [Teknik inceleme raporu](review/abdullah_review.md), [görev dağılımı](CONTRIBUTING.md) ve [izlenebilirlik bölümü](sections/06_traceability.md). Sorumlu alanlar mevcut görev dağılımına göre belirtilmiştir; yeni bir ekip görevlendirmesi veya verilmiş onay anlamına gelmez.

Hocanın iki sayfalık yönergesine göre son teslim **20 Aralık 2026 saat 23:59**, teslim yöntemi **GitHub deposu**. Ayrıntılı karşılaştırma [ödev uygunluk kontrolünde](review/assignment_compliance.md) kayıtlıdır. Paylaşılan şablon, belgeyi üretirken kullanılan şablonla birebir aynıdır.

## Kalan işlerin özeti

| İş | Sorumlu alan / koordinasyon | Tamamlanma ölçütü |
|---|---|---|
| OPEN-1: Dış takvimde silme işleminin kalıcı takibi | Yusuf: veri tasarımı; Akif/Yunus: takvim ve kontrol tasarımı | Randevu yerelde silindikten sonra dış takvimdeki silme işlemi yeniden denenebiliyor; şema ve açıklamalar aynı çözümü tarif ediyor. |
| OPEN-2: Hedefin tamamlanma tarihi | Yusuf: veri tasarımı; Abdullah/Akif: MissionManagement sözleşmeleri | Tamamlanma tarihi ile arşivleme tarihi ayrılmış veya isteğe bağlı özelliğin sürüm kapsamı açıkça belirtilmiş. |
| OPEN-3: Takvim değişiklikleri için 15 dakika hedefi | Yunus: zamanlama; Yusuf: API ve dağıtım kısıtları | Bekleme, zamanlayıcı sapması, API yanıtı ve işleme sürelerini kapsayan bir süre hesabı belgelenmiş. |
| Son ekip incelemesi | Tüm ekip | NFR-I3 kapsamında gerçek inceleme ve düzeltmeler kaydedilmiş. |
| Son belge üretimi ve teslim | Ekipçe belirlenecek teslim sorumlusu | Güncel kaynaklardan üretilmiş, kontrol edilmiş dosyalar dersin teslim kanalına gönderilmiş. |

## OPEN-1 — Dış takvimde silme işleminin kalıcı takibi

**Sorun:** Randevu yerel veritabanından silindiğinde, dış takvim erişilemiyorsa daha sonra yeniden denemek için gerekli bilgi korunmalı. Mevcut `SyncRecord.appointmentId` alanı zorunlu; şemada bekleyen işlemin bir silme olduğunu açıkça gösteren bir alan da yok.

İlgili gereksinimler: FR-54, FR-58 ve FR-83.

- [ ] Silinen randevuya bağımlı olmayan kalıcı bir silme kaydı veya eşdeğer çözüm seçilsin.
- [ ] Dış takvim hesabı, dış etkinlik kimliği ve işlem türünün nerede tutulacağı açıklansın.
- [ ] Yerel silme ile bekleyen dış işlemin kaydı aynı veritabanı işlemi içinde güvenceye alınsın; dış API çağrısı commit sonrasında yapılsın.
- [ ] Dış servis hatası, sunucunun yeniden başlaması ve aynı silmenin tekrar gönderilmesi senaryoları tasarım üzerinden kontrol edilsin.
- [ ] Şema, Bölüm 3.4, ilgili takvim/kontrol açıklamaları ve Bölüm 4 aynı karara göre güncellensin; Bölüm 6'daki açık bulgu durumu düzeltmeye göre değiştirilsin.

İlgili dosyalar:

- [Veri şeması](uml/sdd_data_schema_support.puml)
- [Kalıcı veri yönetimi](sections/03_4_persistent_data.md)
- [Global kontrol](sections/03_6_global_control.md)
- [Servis sözleşmeleri](sections/04_subsystem_services.md)

## OPEN-2 — Hedefin tamamlanma ve arşivlenme tarihleri

**Sorun:** FR-82, arşivlenen hedeflerin tamamlanma tarihini ister. Mevcut `Goal.archivedOn` yalnızca arşivleme tarihini ifade eder; hedef daha önce tamamlanmış olabilir.

İlgili gereksinimler: FR-14 ve FR-82; ikisi de RAD'de Could önceliğindedir.

- [ ] Özelliğin ilk sürümde yer alıp almayacağı kaydedilsin.
- [ ] Özellik yer alacaksa hedefin ne zaman tamamlanmış sayılacağı ve tamamlanma tarihinin nasıl korunacağı tanımlansın.
- [ ] Tamamlanma ve arşivleme tarihleri ayrı ele alınsın; `archivedOn` tamamlanma tarihi yerine kullanılmasın.
- [ ] Veri şeması, `archiveGoal` ve `getAchievements` sözleşmeleri uyumlu hale getirilsin.
- [ ] Özellik ilk sürüme alınmayacaksa bu kapsam kararı açıkça yazılsın; özellik uygulanmış gibi gösterilmesin.

İlgili dosyalar: [Planlama veri şeması](uml/sdd_data_schema.puml), [Bölüm 3.4](sections/03_4_persistent_data.md), [Bölüm 4](sections/04_subsystem_services.md).

## OPEN-3 — Takvim değişiklikleri için 15 dakika hedefi

**Sorun:** NFR-P4 değişikliğin 15 dakika içinde görünmesini hedefler. Her 15 dakikada bir sorgulama yapmak, API yanıtı ve işleme süresi de eklendiğinde bu sınırı tek başına garanti etmez.

- [ ] Sağlıklı dış servis koşulları için şu toplamın 15 dakikayı aşmamasını sağlayacak tasarım seçilsin: en uzun sorgulama beklemesi + zamanlayıcı sapması + API yanıtı + yerel işleme süresi.
- [ ] Gerekirse sorgulama aralığı kısaltılsın; seçilen aralık sağlayıcının API sınırlarıyla karşılaştırılsın.
- [ ] Kullanıcı takvimi yenilediğinde sorgulama başlatılması korunsun.
- [ ] Sağlıklı servis gecikmesi ile dış servis kesintisindeki hata/yeniden deneme davranışı ayrı açıklansın.
- [ ] Bölüm 3.3, Bölüm 3.6, Bölüm 4, Bölüm 6 ve ilgili diyagram notları aynı zamanlama kararını kullansın.
- [ ] Gerçek gecikmenin nasıl ölçüleceği uygulama aşamasındaki kabul kontrolü olarak kaydedilsin; ölçüm yapılmadan hedef sağlandı denmesin.

İlgili dosyalar: [Donanım/yazılım eşlemesi](sections/03_3_hw_sw_mapping.md), [Global kontrol](sections/03_6_global_control.md), [Destek sınıfları diyagramı](uml/sdd_class_support.puml).

## Sürüm kapsamı ve son ekip onayı

- [ ] Mevcut öncelik çelişkisi karara bağlansın: FR-77 ve FR-81 Could, bunlara dayanan NFR-L1 ise Must. Sürüm planı, dışa aktarma ve silme yükümlülüğünü karşılayacak şekilde netleştirilsin.
- [ ] Her bölüm sahibi kendi bölümünü ve kendisine ait diyagramları incelesin; ortak değişikliklerin diğer bölümlere yansımasını kontrol etsin.
- [ ] Özellikle Bölüm 4'te eklenen servisler ile Bölüm 3.2'deki facade ve bağımlılık kuralları karşılaştırılsın.
- [ ] Bölüm 6'daki gereksinim eşleştirmeleri ilgili bölüm sahiplerince doğrulansın.
- [ ] NFR-I3 kapsamında ekip incelemesinin kim tarafından ve ne zaman yapıldığı kaydedilsin. Tamamlanan teknik kontroller, insan ekip onayı yerine yazılmasın.
- [ ] Açık konu kapandığında [inceleme raporu](review/abdullah_review.md), ilgili bölümdeki açıklama ve durum bilgisi birlikte güncellensin.

## Son belge üretimi

Önce değişen PlantUML kaynaklarının PNG'leri yeniden üretilmeli. `--no-uml`, yalnızca PNG'ler kaynakların son haliyle uyumluysa kullanılmalı.

Word kurulu Windows ortamında, `Deliverable2_SDD` dizininden:

```powershell
python build/validate.py
python build/build.py --final --no-uml --word
python build/validate.py --artifacts
```

PlantUML kurulumu da mevcutsa yeniden çizim ve belge üretimi birlikte çalıştırılabilir:

```powershell
python build/build.py --final --word
python build/validate.py --artifacts
```

- [ ] Belge doğrulaması 83 işlevsel gereksinim, 33 işlevsel olmayan gereksinim, 8 tasarım hedefi ve 16 alt sistem için eksiksiz geçsin.
- [ ] 52 Must işlevsel gereksinimin servis karşılıkları korunsun.
- [ ] Şekiller, tablo başlıkları, kaynak bağlantıları ve içindekiler sayfa numaraları kontrol edilsin.
- [ ] Son PDF'de taşan/kesilen tablo, eksik görsel ve eski açık bulgu metni kalmadığı kontrol edilsin.
- [ ] Güncel [Word](SDD_SPTM.docx) ve [PDF](SDD_SPTM.pdf) aynı kaynak sürümüne ait olsun.

## Teslim

Depodaki plana göre Abdullah'ın ekip içi bölüm teslim tarihi **18 Aralık 2026**, ekip son kontrol ve teslim aralığı **19–20 Aralık 2026**. Hocanın yönergesindeki resmi son teslim **20 Aralık 2026 saat 23:59**, teslim yöntemi **GitHub deposu**. Yönergede ayrıca bir saat dilimi veya zorunlu PDF/DOCX uzantısı belirtilmiyor; güncel Word, PDF ve ilgili kaynaklar depoda birlikte tutulabilir.

- [ ] Dosyayı yükleyecek ekip üyesi belirlensin.
- [ ] Dersin istediği dosyalar ve gerekiyorsa kaynak/diyagramlar son sürümleriyle hazırlansın.
- [ ] Ekip onayı tamamlanan çıktı ve gerekli kaynaklar GitHub deposuna eklensin; yükleme/push işlemi tamamlanmış olsun.
- [ ] GitHub'daki dosya yeniden açılarak doğru sürüm olduğu kontrol edilsin ve commit/teslim kaydı saklansın. Yerel dosyanın hazır olması, GitHub'a teslim edildiğini kanıtlamaz.

Bu liste SDD'nin tamamlanması ve teslimi içindir. Uygulama kodu, çalışan sisteme ait performans ölçümleri ve uygulama testleri bu listeyle yapılmış sayılmaz.
