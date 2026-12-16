# Hocanın yönergesine göre uygunluk kontrolü

Kontrol tarihi: 17 Aralık 2026

## İncelenen kaynaklar

- Kullanıcının paylaştığı **CSE443 Project Deliverable #2 - Software Design.pdf**: iki sayfanın tamamı okundu.
- Kullanıcının paylaştığı **CSE443 - SDD_Template.docx**: bölüm açıklamaları ve belge yapısı okundu.
- Projedeki RAD, SDD bölüm dosyaları, UML kaynakları, görev dağılımı ve üretilen DOCX/PDF.

Paylaşılan şablon ile `Deliverable2_SDD/template/SDD_Template.docx` dosyaları bayt düzeyinde aynıdır. SHA-256: `909d6cb1f0734a7133fba8ca5775d4422dcbefcd9ed8152e9e94fd708a4bd9bb`.

Yönerge, karşılaştırmanın ölçütü olarak kullanıldı. Yeni bir GitHub yüklemesi, ekip adına onay veya başka bir dış işlem yapılmadı.

## Abdullah'ın bölümleri

| İster ve kaynak | Belgede karşılığı | Sonuç |
|---|---|---|
| Önceki sistem yoksa benzer sistemlerin mimarileri araştırılabilir; kullanılan varsayımlar ve ortak sorunlar açıklanmalı. PDF s. 1, şablon Bölüm 2. | [Bölüm 2](../sections/02_current_architecture.md): Todoist, TickTick, Microsoft To Do/Outlook; istemciler, veri/senkronizasyon, takvim ve bildirim davranışı; 12 kaynak; Lessons for SPTM. | Karşılanıyor. Yönerge belirli bir araç sayısı veya sayfa sınırı koymuyor; 3–4 araç ve yaklaşık bir sayfa, ekip içi çalışma hedefiydi. |
| Her alt sistemin servisleri operasyonlarla tanımlanmalı. PDF s. 1, şablon Bölüm 4. | [Bölüm 4](../sections/04_subsystem_services.md): SS-5–SS-15 için facade operasyonları; listener/provider arayüzleri; SS-3/SS-4 istemci/API örnekleri; SS-1/SS-2/SS-16 için sınır ve repository operasyonları. | Karşılanıyor. Kontrolde son üç alt sistemin operasyonları ayrıca açık hale getirildi; ayrıntılı uygulama arayüzleri nesne tasarımına bırakılıyor. |
| Müşterinin terimlerini ve belgede tutarlı terminolojiyi koruyan sözlük. Şablon Bölüm 5. | [Bölüm 5](../sections/05_glossary.md): RAD'nin 24 terimi dahil 51 alfabetik terim. | Karşılanıyor. |
| RAD'ye izlenebilirlik; her gereksinim bir veya daha fazla alt sistem ve sınıfa bağlanmalı. PDF s. 2, şablon Bölüm 6. | [Bölüm 6](../sections/06_traceability.md): 83 FR ve 33 NFR için açık alt sistem/sınıf veya arayüz eşleştirmesi; 8 tasarım hedefi; 16 alt sistemin kapsamı. | Karşılanıyor. Önceden yalnızca araç, belge veya genel sorumluluk adı içeren süreç satırlarına mevcut modelden ilgili sınıflar eklendi. Süreç gereksinimleri bir uygulama fonksiyonu yapılmış gibi gösterilmiyor. |
| Gereksinimler, use case'ler, paketler ve sınıflar arasında tutarlı adlandırma. PDF s. 2. | RAD sınır/kontrol sınıfları, SDD sınıf diyagramları, Tablo 3.2-1 alt sistem adları ve Bölüm 3.4 repository adları temel alınıyor. | Açık FR/NFR eşleştirmelerinin her biri mevcut bir model sınıfı/arayüzü ve alt sistem kimliği içeriyor; 50 özgün facade/arayüz operasyon imzası korunuyor. |

**Sonuç:** Abdullah'a atanan dört bölümün içerik ve izlenebilirlik kapsamı, paylaşılan yönerge ve şablona göre hazırlanmış durumda. Bu sonuç aşağıdaki ortak tasarım bulgularının çözüldüğü veya GitHub tesliminin yapıldığı anlamına gelmez.

## Ekip belgesi ve teslim

| İster ve kaynak | Kontrol sonucu |
|---|---|
| Verilen şablona göre kapsamlı SDD. PDF s. 1. | Aynı şablon kullanılıyor; altı ana bölüm ve Bölüm 3.1–3.7 mevcut. Kapak, içindekiler, bölüm numaraları, tablolar, kaynak bağlantıları ve mevcut 10 diyagram DOCX/PDF'de bulunuyor. |
| Tasarım hedefleri, alt sistem ayrıştırması ve UML sınıf diyagramları. PDF s. 1. | Bölüm 1.2 ve 3.2'de; sınıf kaynakları `sdd_class_planning`, `sdd_class_calendar`, `sdd_class_support`. |
| Donanım/yazılım eşlemesi ve UML deployment diyagramı. PDF s. 1. | Bölüm 3.3 ve `sdd_deployment`; cihaz/çalıştırma ortamı stereotipleri ve etiketli iletişim yolları mevcut. |
| Veri yönetimi, erişim kontrolü, global kontrol ve sınır durumları. PDF s. 1 ve şablon. | Bölüm 3.4–3.7, erişim matrisleri, veri şemaları, rollover sequence diyagramı ve sunucu durum diyagramı mevcut. Aşağıdaki ortak tasarım bulguları açık kalıyor. |
| UML uyumlu notasyon ve açık etiketleme. PDF s. 2. | Kaynaklarda sınıf/arayüz ayrımı, ilişki çoklukları, deployment stereotipleri, sequence activation/return/create gösterimleri ve state geçişleri incelendi. Kaynaklar bu kontrol sırasında değiştirilmedi; bağımsız bir UML doğrulayıcısı çalıştırıldığı veya her tasarım kararının onaylandığı iddia edilmiyor. |
| GitHub deposunda teslim. PDF s. 1. | **Teslim doğrulanmadı.** Bu çalışma klasöründe `.git` yok ve kontrol edilen kaynaklarda doğrulanabilir bir teslim commit'i sunulmadı. Yerel DOCX/PDF hazır; GitHub'a ekleme ve sürüm kontrolü ekip teslim adımı. |
| Son teslim tarihi. PDF s. 1. | **20 Aralık 2026, 23:59.** Yönergede saat dilimi ayrıca belirtilmiyor. 18 Aralık, ekip içindeki Abdullah bölüm teslim hedefi; resmi ders tarihi değil. |

Yönerge sayfa sınırı, özel dosya adı, yalnızca PDF zorunluluğu veya bu teslimde çalışan uygulama kodu şartı belirtmiyor. RAD'deki ileride uygulanacak test ve performans gereksinimleri bu tasarım belgesi kontrolüyle yapılmış sayılmıyor.

## Açık kalan ortak işler

1. **OPEN-1:** Yerel randevu silindikten sonra dış takvim silmesinin kalıcı olarak yeniden denenmesini sağlayacak veri tasarımı.
2. **OPEN-2:** İsteğe bağlı FR-82 için hedefin tamamlanma tarihinin arşivleme tarihinden ayrı tutulması.
3. **OPEN-3:** NFR-P4'teki 15 dakika sınırı için sorgulama beklemesiyle birlikte API/işleme süresini de kapsayan süre hesabı.
4. RAD'deki FR-77/FR-81 Could ile NFR-L1 Must öncelik ilişkisinin sürüm planında netleştirilmesi.
5. Projenin kendi NFR-I3 gereksinimine göre son insan ekip incelemesi ve GitHub teslimi. Bu inceleme koşulu ayrı bir onay kaydı olarak kalır; AI yardımıyla yapılan teknik kontrol tamamlandı diye kapatılmadı.

Ayrıntılar: [teknik inceleme](abdullah_review.md) ve [son yapılacaklar](../SON_YAPILACAKLAR.md).

## Kontrol komutları

`Deliverable2_SDD` dizininden:

```powershell
python build/validate.py
python build/build.py --final --no-uml --word
python build/validate.py --artifacts
```

Diyagram kaynakları değişmediyse mevcut PNG'ler kullanılabilir; değiştiyse önce yeniden çizilmelidir. Doğrulayıcı bu kontrolde, her FR/NFR satırının alt sistem kimliği ve mevcut modelden isimlendirilmiş bir sınıf/arayüz içermesini denetleyecek şekilde genişletildi.

**Gerçekleşen sonuç:** Kaynak ve üretilen belge kontrolleri geçti: 83 FR, 33 NFR, 8 tasarım hedefi, 16 alt sistem, 52 Must gereksinimin servis karşılığı ve 50 özgün operasyon imzası doğrulandı. Word üzerinden belge yeniden üretildi; güncel PDF 48 sayfa. İçindekilerde Bölüm 4 sayfa 27, Bölüm 5 sayfa 38, Bölüm 6 sayfa 40 olarak güncel. Yeni operasyon tablosunun bulunduğu sayfa 37 ve güncellenen NFR tablosunun bulunduğu sayfa 45 görsel olarak kontrol edildi; incelenen içerikte taşma veya kesilme görülmedi.
