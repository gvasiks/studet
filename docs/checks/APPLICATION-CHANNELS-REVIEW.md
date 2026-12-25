# Каналы подачи — черновики на проверку

Собрано 2026-10-05. Это черновики таблицы `application_channel`: где подают
документы в каждый вуз на каждом уровне. На сайте ссылка появляется **только
после вашего подтверждения** — «через кого подача» относится к полям правила 6.

Источник данных — `pipeline/src/seed_application_channels.py`; эта таблица
печатается командой `python src/seed_application_channels.py --review`.

## Итог сбора

- Черновиков: **64** строк для **43** учреждений из 44.
- Закрывают 85 из 86 пар «вуз, уровень» каталога — 897 программ из 899.
- С дословной цитатой из источника: 40 строк; без цитаты: 24.
- Не собрано: Novikontas Jūras koledža (2 программы) — см. раздел 4.

## Что проверять в каждой строке

1. Ссылка открывается и ведёт туда, где абитуриент **с латвийским
   образованием** подаёт документы или читает, как их подать, на этот уровень.
2. Тип верный: «единая подача» (одна заявка через государственный портал)
   или «в сам вуз».
3. Страница не устарела: осенью многие вузы пишут, что набор закончен, а
   порядок на следующий год появится позже.

Чего в таблице нет: порядка для иностранных абитуриентов (это выпуск 4) и
сроков подачи (они хранятся отдельно, в `application_round`).

**Когда пересматривать:** в декабре, после того как вузы до 30 ноября
опубликуют правила на 2027/28 год. Состав участников единой подачи
объявляется на каждый год заново — список ниже относится к набору 2026 года.

**2026-12-20:** на главной `vienotauznemsana.lv` всё ещё набор 2026 года (те же восемь вузов), состава на
2027 год нет. `robots.txt` портала закрывает вход ИИ-агентам (ClaudeBot, anthropic-ai), поэтому дальше его читает
только владелец; я прочитал главную до того, как посмотрел `robots.txt`, — ошибка, больше не захожу.

**Что говорят правила 2027/28 самих вузов** (копии в `docs/source-documents/`, просмотр 2026-12-20). Единую подачу
(VUPP, заявление через `latvija.lv`) прямо называют правила четырёх из восьми прошлогодних участников:

| Вуз | Документ | Что сказано |
|---|---|---|
| RTU | `rtu/uznemsanas-noteikumi-pamatstudijas-2027-28.html`, п. 17.1 | «Elektroniski Vienotās uzņemšanas pamatstudiju programmu informācijas sistēmā…» |
| DU | `du/uznemsanas-noteikumi-pamatstudijas-2027.pdf`, п. 2.1.1 и 4.12 | заявление и итоги конкурса на `latvija.lv` |
| Ventspils | `venta/uznemsanas-noteikumi-2027-28.pdf`, п. 2.1 | «…vienotās uzņemšanas pamatstudiju programmās (VUPP) informācijas sistēmā» |
| ViA | `via/uznemsanas-noteikumi-2027-28.pdf`, п. 2.1.1 | «…Vienotās uzņemšanas pamatstudiju programmu informācijas sistēmā (turpmāk - VUPP IS)…» |

У LU (`uzn-prasibas-pamat-2027-28.pdf` — требования, а не порядок подачи) и LBTU о способе подачи в просмотренных файлах
ничего нет; правил 2027/28 EKA и RNU у нас нет (RNU по `rules_watch` — только 2026/27). Подтверждать строки раздела 1 всё
равно по составу портала на 2027 год — эти четыре вуза его не заменяют, но строки RTU, DU, Ventspils и ViA можно показать
владельцу первыми.

**Решение владельца 2026-12-20: «Ждём портал».** Строки RTU, DU, Ventspils и ViA по их правилам заранее не
подтверждаем: весь раздел 1 — после того, как портал объявит состав 2027 года. Состав смотрит владелец.

## 1. Единая подача — 15 строк, 8 вузов

Все строки ведут на одну услугу: https://latvija.gov.lv/Services/54419
(«Elektroniskā pieteikšanās studijām pamatstudiju programmās»).

Источник — https://vienotauznemsana.lv/ : Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)

Вузы: `du`, `eka`, `lbtu`, `lu`, `rnu`, `rtu`, `venta`, `via`. У всех — бакалавриат и, где есть, программы короткого
цикла (колледж-уровень).

Что стоит проверить отдельно:
- **RNU** (Rīgas Ziemeļvalstu augstskola) — в списке участников есть, но на
  своём сайте вуз предлагает собственную форму `apply.rnu.lv`. Возможно, обе
  дороги действуют одновременно.
- **EKA** — частный вуз в списке участников; на его сайте фразы о порядке
  подачи я не нашёл.
- Все ли программы уровня идут через единую подачу: заочные, англоязычные,
  программы Морской академии РТУ (по сайту единой подачи, заявку туда нельзя
  подтвердить электронно — только лично).
- **RSU в списке участников нет** — у него собственная система (раздел 2).
  В плане проекта было записано обратное («государственные — единая подача»).

| Вуз | Уровень | Куда ведёт ссылка | Источник | Цитата из источника | Заметка |
|---|---|---|---|---|---|
| `lu` | бакалавриат | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `lu` | колледж | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `rtu` | бакалавриат | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `rtu` | колледж | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `lbtu` | бакалавриат | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `lbtu` | колледж | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `du` | бакалавриат | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `du` | колледж | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `venta` | бакалавриат | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `venta` | колледж | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `via` | бакалавриат | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `eka` | бакалавриат | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `eka` | колледж | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» |  |
| `rnu` | бакалавриат | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» | У RNU есть и собственная форма apply.rnu.lv («Aizpildi RNU tiešsaistes pieteikuma formu») — проверить, что для бакалавриата верна единая подача. |
| `rnu` | колледж | https://latvija.gov.lv/Services/54419 | https://vienotauznemsana.lv/ | «Vienoto uzņemšanu rīkoja Ekonomikas un kultūras augstskola, Daugavpils Universitāte, Latvijas Biozinātņu un tehnoloģiju universitāte, Latvijas Universitāte, Rīgas Tehniskā universitāte, Rīgas Ziemeļvalstu augstskola, Ventspils Augstskola un Vidzemes Augstskola. […] Pieteikties elektroniski var […] vienotajā valsts pārvaldes pakalpojumu portāla e-pakalpojumā “Elektroniskā pieteikšanās studijām pamatstudiju programmās”. (otrais teikums — no vienotauznemsana.lv/daliba/ka-pieteikties/)» | У RNU есть и собственная форма apply.rnu.lv («Aizpildi RNU tiešsaistes pieteikuma formu») — проверить, что для бакалавриата верна единая подача. |

## 2. Подача в сам вуз — с цитатой (25 строк)

| Вуз | Уровень | Куда ведёт ссылка | Источник | Цитата из источника | Заметка |
|---|---|---|---|---|---|
| `rtu` | магистратура | https://www.rtu.lv/lv/studijas/uznemsana/pieteiksanas-magistra-limena-studijam | та же страница | «Dokumentu iesniegšana maksas studiju vietās otrā cikla augstākās izglītības (maģistra) studiju programmās norisinās elektroniski un klātienē RTU Uzņemšanas un servisa nodaļas darba laikā» |  |
| `rtu` | докторантура | https://www.rtu.lv/lv/studijas/doktora-limena-studijas/uznemsana-doktora/uznemsanas-process | та же страница | «Piesakoties doktorantūras vakancei, gan pretendenti uz budžeta vietām, gan tie, kuri plāno studēt par fizisko un juridisko personu līdzekļiem, iesniedz visus nepieciešamos dokumentus […], nosūtot tos uz e‑pastu: doktorantura@rtu.lv.» |  |
| `rnu` | все уровни | https://rnu.lv/uznemsana/pieteiksanas-kartiba/ | та же страница | «Aizpildi RNU tiešsaistes pieteikuma formu. […] Iesniedz dokumentus elektroniski vai klātienē atbilstoši Uzņemšanas komisijas norādījumiem.» |  |
| `venta` | магистратура | https://www.venta.lv/pieteiksanas-magistra-studiju-programmam | та же страница | «sūtot elektroniski parakstītu pieteikumu uz e-pastu studijas@venta.lv vai papīrā pašrocīgi parakstītu pa pastu uz adresi Inženieru iela 101, Ventspils, LV-3601, adresējot to Ventspils Augstskolas Uzņemšanas komisijai.» | Страница «Kā pieteikties maģistra studijām?»; ссылка на неё — со страниц магистерских программ. |
| `rsu` | бакалавриат | https://uznemsana.rsu.lv/ | https://www.rsu.lv/studiju-iespejas/uznemsana-pamatstudiju-programmas | «RSU e-Uzņemšanā ir iespējams pieteikties tikai ar Latvija.lv autorizācijas starpniecību.» | RSU нет в списке участников единой подачи 2026 года. |
| `rsu` | колледж | https://uznemsana.rsu.lv/ | https://www.rsu.lv/studiju-iespejas/uznemsana-pamatstudiju-programmas | «RSU e-Uzņemšanā ir iespējams pieteikties tikai ar Latvija.lv autorizācijas starpniecību.» | RSU нет в списке участников единой подачи 2026 года. |
| `rsu` | магистратура | https://uznemsana.rsu.lv/ | https://www.rsu.lv/uznemsana-magistra-studiju-programmas | «Pēc apstiprinājuma e-pasta saņemšanas tev ir jāatgriežas savā elektroniskajā pieteikumā (RSU e-Uzņemšanā) un no savas puses jāapstiprina pieteikums.» |  |
| `rsu` | докторантура | https://uznemsana.rsu.lv/ | https://www.rsu.lv/uznemsana-doktorantura | «Elektroniskā pieteikšanās studijām 3.08.–25.09. plkst. 16» |  |
| `lma` | магистратура | https://apply.lma.lv/ | та же страница | «Sveicam, Latvijas Mākslas akadēmijas elektroniskās reģistrēšanās sistēmā! […] Reģistrēšanās un pieteikšanās studijām Latvijas Mākslas akadēmijas maģistra programmā 2026./2027. studiju gadā no 1. aprīļa plkst.12:00 līdz 9. jūlija plkst. 23:59» | В меню lma.lv раздела приёма нет; сюда ведёт кнопка «PIETEIKTIES STUDIJĀM» со страниц специальностей. |
| `lma` | бакалавриат | https://apply.lma.lv/ | та же страница | «Sveicam, Latvijas Mākslas akadēmijas elektroniskās reģistrēšanās sistēmā!» | Тексты на странице говорят о магистратуре. Что бакалавриат подаётся там же — НЕ подтверждено; проверить по правилам приёма бакалавриата на lma.lv. |
| `lnaa` | все уровни | https://www.klustikaravirs.lv/pieteikties | https://www.naa.mil.lv/lv | «Latvijas pilsoņi no 18 gadiem var pieteikties dažādiem dienestiem un apmācībām, aizpildot pieteikuma anketu tiešsaistē.» | Ссылка «Piesakies» с главной страницы LNAA ведёт на klustikaravirs.lv; цитата — оттуда. |
| `turiba` | все уровни | https://www.turiba.lv/lv/uznemsana | та же страница | «Aizpildi elektronisko pieteikšanās formu. […] Sagatavo iesniedzamos dokumentus un dodies uz augstskolu vai iesniedz tos attālināti, ja tev ir drošs elektroniskais paraksts.» |  |
| `riseba` | все уровни | https://riseba.lv/nac-studet/ka-pieteikties-studijam/ | та же страница | «Pietiekties studijām var gan tiešsaistē, gan arī klātienē, ierodoties augstskolā.» |  |
| `tsi` | все уровни | https://tsi.lv/future-students/admission/ | та же страница | «Applications are made online, at the official admission portal admission.tsi.lv. Submit your documents electronically in just a few clicks!» |  |
| `bsa` | все уровни | https://bsa.edu.lv/index.php/lv/uznemsana/e-pieteikums-studijam.html | та же страница | «Pieteikumu iesniegšana, aizpildot elektronisko veidlapu un augšupielādējot nepieciešamos dokumentus:» |  |
| `sse-riga` | бакалавриат | https://www.sseriga.edu/education/bachelor/admission | та же страница | «Step 1: Submit the Online Application by April 6, 2027» |  |
| `ekra` | все уровни | https://kra.lv/studiju-programmas/studentu-uznemsana/ | та же страница | «Aizpildi elektronisko Pieteikuma veidlapu» |  |
| `bvk` | все уровни | https://www.bvk.lv/uznemsana/ | та же страница | «Uzņemšanai nepieciešamos dokumentus iesniedz elektroniski – bvk@bvk.lv vai BVK birojā Rīgas centrā, Alberta ielā 13, iepriekš saskaņajot ierašanās laiku.» |  |
| `dmk` | все уровни | https://dmk.lv/uznemsanas-noteikumi/ | та же страница | «Pieteikšanās studijām īsā cikla profesionālās Augstākās izglītības programmās 2026./2027. akadēmiskajam gadam notiks klātienē» |  |
| `gfk` | все уровни | https://www.koledza.lv/index.php/lv/uznemsana | та же страница | «Pieteikšanās studijām elektroniski no 2. aprīļa» |  |
| `juridiska-koledza` | все уровни | https://jk.lv/uznemsana/uznemsana/iesniedzamie-dokumenti/ | та же страница | «Pieteikšanās studijām notiek elektroniski. […] Lūdzu, aizpildiet pieteikuma veidlapu elektroniski!» |  |
| `malnavas-koledza` | все уровни | https://malnavaskoledza.lv/lv/uznemsana-isa-cikla-profesionala-augstaka-izglitiba | та же страница | «Dokumentus var iesniegt klātienē, ierodoties LBTU Malnavas koledžas Studiju daļā, 63. kabinetā […] vai elektroniski, parakstītus ar drošu elektronisko parakstu, nosūtot uz e-pasta adresi» |  |
| `rbk` | все уровни | https://www.rck.lv/augstaka-izglitiba/uznemsana/ | та же страница | «DOKUMENTU IESNIEGŠANA ELEKTRONISKI LĪDZ 2026. GADA 6.SEPTEMBRIM […] Piesakies studijām un iesniedz dokumentus šeit;» |  |
| `rmenk` | все уровни | https://college.lv/uznemsanas-kartiba/ | та же страница | «Lai pieteiktos studijām reflektantam ir jāaizpilda elektroniskā pieteikuma forma pievienojot visus nepieciešamos dokumentus.» |  |
| `vrsk` | все уровни | https://www.vrk.rs.gov.lv/lv/isa-cikla-profesionalas-augstakas-izglitibas-programma-robezapsardze | та же страница | «Uzņemšanas noteikumi pilna un nepilna laika studijām Valsts robežsardzes koledžā 2026.gadā» | Страница программы короткого цикла «Robežapsardze»; цитата — название документа с правилами приёма на ней. Порядок подачи — в самих правилах. |

## 3. Подача в сам вуз — без цитаты (24 строк), проверить в первую очередь

Страница приёма найдена по ссылке «Uzņemšana» (или «Apply») с главной
страницы вуза, но фразы о том, как подавать документы, на ней автоматически
не нашлось. Ссылка может вести не на ту страницу.

| Вуз | Уровень | Куда ведёт ссылка | Источник | Цитата из источника | Заметка |
|---|---|---|---|---|---|
| `lu` | магистратура | https://www.lu.lv/gribustudet/uznemsanas-kartiba/magistra-limena-studijas/ | та же страница | нет | На 2026-10-05 страница сообщает, что набор закончен, сведения на 2027/28 появятся позже. |
| `lu` | докторантура | https://doktorantura.lu.lv/uznemsana/ | та же страница | нет |  |
| `lbtu` | все уровни | https://www.lbtu.lv/lv/uznemsana-latvijas-biozinatnu-un-tehnologiju-universitate-lbtu | та же страница | нет | Общая страница приёма; для магистратуры на ней ссылка «pieteikuma anketa» (lbtu.lv/lv/pieteiksanas/magistriem). |
| `du` | все уровни | https://du.lv/gribu-studet/uznemsana/ | та же страница | нет | Общая страница «Uzņemšana 2026. gadā» с правилами приёма по уровням (PDF). |
| `via` | все уровни | https://va.lv/uznemsana | та же страница | нет | Общая страница приёма; для иностранцев там же ссылка на va.dreamapply.com. |
| `eka` | все уровни | https://www.augstskola.lv/?parent=96&lng=lva | та же страница | нет | Страница «Uzņemšanas prasības» найдена по ссылке с главной; фразы о порядке подачи не нашлось. |
| `lka` | все уровни | https://lka.edu.lv/lv/gribu-studet-akademija/ | та же страница | нет |  |
| `jvlma` | все уровни | https://www.jvlma.lv/studijas/uznemsana | та же страница | нет | На странице — ссылки на формы заявлений (Google Forms) и документы по уровням. |
| `rgsl` | все уровни | https://apply.rgsl.edu.lv/ | https://www.rgsl.edu.lv/ | нет | Ссылка «Apply» в шапке сайта RGSL. |
| `rai` | все уровни | https://rai.lv/news/uznemsana/uznemsana-2026-2027/tiessaites-pieteikuma-forma/ | https://rai.lv/news/uznemsana/uznemsana-2026-2027/ | нет | Адрес с годом набора (2026-2027) — в следующем сезоне сменится. |
| `lutera` | все уровни | https://luteraakademija.lv/?ct=uznemsana | та же страница | нет |  |
| `rarzi` | все уровни | https://www.rarzi.lv/uz%C5%86em%C5%A1ana | та же страница | нет | На странице — анкеты бакалавра и магистра (Google Docs). |
| `rti` | все уровни | https://garigais.lv/programma/ | та же страница | нет | Кнопка «PIETEIKTIES» ведёт на страницу контактов; правила приёма — PDF 2023 года. |
| `alberta` | все уровни | https://www.alberta-koledza.lv/?parent=19&lng=lva | та же страница | нет | На странице ссылка на систему pieteikumi.alberta-koledza.lv. |
| `hotel-school` | все уровни | https://hotelschool.lv/prasibas-reflektantiem/ | та же страница | нет | На странице ссылка на форму hotelschool.lv/tiessaistes-pieteikuma-forma/. |
| `psmk` | все уровни | https://psk.lu.lv/uznemsanas-noteikumi | та же страница | нет |  |
| `r1mk` | все уровни | https://www.rmk1.lv/lv/studiju-iespejas/uznemsana/ | та же страница | нет |  |
| `rmk` | все уровни | https://rmkoledza.lu.lv/lv/nac-studet/ | та же страница | нет |  |
| `rtk` | все уровни | https://www.rtk.lv/lv/uznemsana-koledza | та же страница | нет |  |
| `siva` | все уровни | https://www.siva.gov.lv/lv/izglitibas-programmas | та же страница | нет |  |
| `skmk` | все уровни | https://rcmc.lv/studiju-programmas/pieteiksanas-studijam/ | та же страница | нет | Заголовок страницы — «Pieteikšanās studijām». |
| `ucak` | все уровни | https://www.ucak.vugd.gov.lv/lv/uznemsana-studijam-0 | та же страница | нет | Заголовок страницы — «Uzņemšana studijām». |
| `vpk` | все уровни | https://www.policijas.koledza.gov.lv/lv/uznemsanas-noteikumi-0 | та же страница | нет | На странице ссылка «elektroniskais pieteikums» (e-studijas.vp.gov.lv/uznemsana). |
| `ljk` | все уровни | https://ljk.lv/uznemsana | та же страница | нет | На главной ljk.lv рядом — ссылка «UZŅEMŠANAS ANKETA» (registracija.ljk.lv). 2026-10-05 сайт сначала не отвечал (HTTP 522), потом открылся. |

## 4. Не собрано

| Что | Почему |
|---|---|
| `novikonta` | страницы колледжа на novikontas.org отдают 404 — и адрес из базы (/college/lv), и ссылка «Novikontas Academy» с главной страницы самого сайта, и /college/lv/ka_iestaties, которую показывает поиск |

У этих программ блока «Kur pieteikties» не будет, пока запись не появится.

## 5. Проверка 2026-12-20 — три партии

Все 49 строк «подача в сам вуз» проверены, кроме сайтов, закрытых для ИИ-агентов. Где страницу можно было прочитать
(41 строка), ссылка открывается.

**Партия 1 — 23 строки, страница сама говорит о подаче документов. «Подтверждаю каналы» — эти 23:**
`alberta`, `bsa`, `bvk`, `ekra`, `gfk`, `hotel-school`, `juridiska-koledza`, `lnaa`, `rai`, `rbk`, `riseba`, `rmenk`, `rsu` (все
четыре уровня), `rtk`, `rtu` (магистратура и докторантура), `sse-riga` (бакалавриат), `venta` (магистратура), `vpk`, `vrsk`.
У `rai` в адресе год набора (2026-2027): заменить, когда вуз откроет страницу нового набора. Старые цитаты у `gfk`, `rbk`,
`rsu`, `vrsk` со страниц ушли (сменился сезон), порядок подачи на страницах назван по-прежнему.

**Подтверждено 2026-12-20** (владелец: «Подтверждаю всё»): 23 строки отмечены, цитаты у `gfk`, `rbk`, `rsu` (три уровня) и
`vrsk` заменены на нынешние. Проверено на сборке: блок «Kur pieteikties» стоит на карточках этих учреждений; у `du`,
`lbtu`, `via`, `eka`, `turiba` и магистратуры `sse-riga` его нет.

**Партия 2 — 21 строка, посмотреть глазами.** Закрыты для ИИ-агентов: `lka`, `lma` (две), `malnavas-koledza`, `rgsl`, `tsi`,
`turiba`. Страница открывается, но ясной фразы о подаче не нашлось или она прошлогодняя: `dmk`, `jvlma`, `ljk`, `lu`
(магистратура и докторантура), `lutera`, `psmk`, `r1mk`, `rarzi`, `rmk`, `rti`, `siva`, `skmk`, `ucak`.

**Партия 3 — 5 строк, ждут портал вместе с разделом 1:** `du`, `eka`, `lbtu`, `rnu`, `via`. Они записаны на все уровни. Если
подтвердить их раньше единой подачи, карточка бакалавриата возьмёт эту строку (`matchChannel`) и отправит человека в
вуз вместо `latvija.lv`.

## Как подтвердить

Подтверждение — в Supabase Studio, SQL Editor. Имя в `verified_by` — ваше.

Одна запись вуза и уровня:

```sql
update application_channel ac
set verified_at = now(), verified_by = 'ваше имя'
from university u
where u.id = ac.university_id
  and u.slug = 'rsu'
  and ac.degree_level = 'master';
```

Запись «все уровни» — вместо последней строки `and ac.degree_level is null;`.

Все строки единой подачи разом (после проверки списка участников):

```sql
update application_channel
set verified_at = now(), verified_by = 'ваше имя'
where channel_type = 'unified_portal';
```

Исправить ссылку перед подтверждением:

```sql
update application_channel ac
set url = 'https://…', source_url = 'https://…'
from university u
where u.id = ac.university_id and u.slug = 'lka' and ac.degree_level is null;
```

Посмотреть, что ещё не подтверждено:

```sql
select u.slug, ac.degree_level, ac.channel_type, ac.url
from application_channel ac
join university u on u.id = ac.university_id
where ac.verified_at is null
order by u.slug, ac.degree_level;
```

Повторный запуск `seed_application_channels.py --apply` подтверждённые
строки не трогает.

## 6. Партия 2, повторный просмотр 2026-12-25

Четырнадцать страниц, открытых для ИИ-агентов, прочитаны заново. **11 подтверждены владельцем 2026-12-25** («Подтверждаю 11 каналов»), у пяти из них ссылка заменена на точную:

| Вуз | Ссылка | Что на странице |
|---|---|---|
| `lu`, магистратура | https://www.lu.lv/gribustudet/uznemsanas-kartiba/magistra-limena-studijas/ (прежняя) | три способа: выпускники ЛУ с 2003 года — электронно, выпускники других вузов — электронная анкета, лично на факультете |
| `jvlma` | https://www.jvlma.lv/studijas/uznemsana (прежняя) | правила приёма 2027/28 и бланки заявлений |
| `dmk` | https://dmk.lv/uznemsanas-noteikumi/ (прежняя) | «Pieteikšanās studijām … notiks klātienē», перечень документов; даты 2026 года |
| `psmk` | https://psk.lu.lv/uznemsanas-noteikumi (прежняя) | правила 2027/28 и что взять с собой, «Nākot pieteikties studijām…» |
| `rarzi` | https://www.rarzi.lv/uz%C5%86em%C5%A1ana (прежняя) | анкеты бакалавриата и магистратуры |
| `ucak` | https://www.ucak.vugd.gov.lv/lv/uznemsana-studijam-0 (прежняя) | ведёт на страницы очного и заочного приёма; на очной правила 2027/28 и бланки |
| `r1mk` | https://www.rmk1.lv/lv/studiju-iespejas/ieraksts/pirma-limena-profesionalas-augstakas-izglitibas-uznemsanas-noteikumi/ (**новая**) | правила 2027/28: электронно с 28 июня, лично с 5 июля, до 20 августа 2027 |
| `ljk` | https://ljk.lv/uznemsana/pec-vidusskolas (**новая**) | кнопки «Esmu gatavs pieteikties» на анкету каждой программы |
| `siva` | https://www.siva.gov.lv/lv/uznemsana (**новая**) | «Piesakies studijām… aizpildot elektroniskās pieteikšanās anketu»; даты 2026 года |
| `lutera` | https://luteraakademija.lv/?ct=uzn_not (**новая**) | правила приёма 2026/27, порядок подачи и сбор |
| `rti` | https://garigais.lv/ka-iestaties/ (**новая**) | «Dokumentus iesniegt vai sūtīt pa pastu» и адрес |

**Не предлагаются (3):** `lu`, докторантура, `rmk` и `skmk` — на страницах не сказано, как подать документы. У `skmk` страница
«Pieteikšanās studijām» сейчас — подписка на новости, другой на сайте не нашлось. Вернуться весной.

**Закрыты для ИИ-агентов (7), смотрит владелец:** `lka`, `lma` (бакалавриат и магистратура), `malnavas-koledza`, `rgsl`, `tsi`, `turiba`.
