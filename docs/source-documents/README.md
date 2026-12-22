# Копии документов-источников формул

Протокол источника формулы (план работ, неделя 3). Формулу нельзя подтвердить
(`verified_at`), пока у неё не заполнены адрес документа, номер и дата, а
копия документа не лежит здесь: проверку делает сама база (ограничение
`formula_verified_needs_protocol`). Личный опыт поступления источником не
является — коэффициенты меняются каждый год.

Хэш копии считает `pipeline/src/seed_formulas.py` из файла при каждом
запуске, вручную его не вписывают.

| Файл | Что это | Откуда | Получено | Формулы |
|---|---|---|---|---|
| `venta/uznemsanas-noteikumi-2026-27-pielikums-2-grozits-06-2026.pdf` | Uzņemšanas noteikumi Ventspils Augstskolā 2026./2027., Senāta lēmums Nr. 25-39 (27.11.2025) **с двумя поправками**: Nr. 26-3 (28.01.2026) и Nr. 26-28 (18.06.2026); 20 страниц, 397 КБ | [irp.cdn-website.com](https://irp.cdn-website.com/f6b5d556/files/uploaded/26-28_Pielikums-2_Uznemsanas_noteikumi_2026-2027_grozits_06-2026.pdf) | 2026-09-20 | 7 |
| `venta/uznemsanas-noteikumi-2027-28.pdf` | Uzņemšanas noteikumi Ventspils Augstskolā 2027./2028., Senāta lēmums Nr. 26-45 (30.11.2026); файл от 30.11.2026, 316 КБ | [irp.cdn-website.com](https://irp.cdn-website.com/f6b5d556/files/uploaded/Uznemsanas_noteikumi_LV_2027-28.pdf) | 2026-11-30 | 9 |
| `venta/uznemsanas-noteikumi-2027-28-12122026.pdf` | то же решение, **заменённый файл от 12.12.2026** (отличия — `docs/checks/RULES-2027-28-REVIEW.md`), 315 КБ | [irp.cdn-website.com](https://irp.cdn-website.com/f6b5d556/files/uploaded/Uznemsanas_noteikumi_LV_2027-28-8c02b295.pdf) | 2026-12-22 | 0 |
| `lu/1-4-588-2024-piel-kons-04.07.25-2025-26.pdf` | Uzņemšanas prasības un kritēriji pamatstudijās **2025./2026.**, LU rīkojums Nr. 1-4/588 (28.11.2024) с поправками до 04.07.2025; 54 страницы, 786 КБ | [lu.lv](https://www.lu.lv/fileadmin/user_upload/lu_portal/gribustudet/pamatstudijas/1-4-588-2024_1._piel_kons_04.07.25.pdf) | 2026-09-20 | 26 — закрыты (`valid_to`), заменены формулами 2026/27 |
| `lu/uzn-prasibas-pamat-2026-27.pdf` | Uzņemšanas prasības un kritēriji pamatstudijās **2026./2027.**, LU rīkojums Nr. 1-4/506 (27.11.2025) с поправками 1-4/22, 1-4/105, 1-4/167, 1-4/195, 1-4/250 до 03.07.2026; 68 страниц, 596 КБ | [lu.lv](https://www.lu.lv/fileadmin/user_upload/LU.LV/www.lu.lv/Gribu_studet/Uznemsanas_dokumenti/uzn_prasibas_pamat_26_27.pdf) | 2026-09-20 | 47 (`pipeline/src/formulas_lu.py`) |
| `lu/uznemsanas-prasibas-un-kriteriji-2026-27.html` | То же на **2026./2027.**, страница сайта (PDF нет): agrā uzņemšana с 02.03.2026, vasaras с 09.07.2026 | [lu.lv](https://www.lu.lv/gribustudet/normativie-dokumenti/uznemsanas-prasibas-un-kriteriji-pamatstudijas-2026/2027-akademiskaja-gada/) | 2026-09-20 | справочно (общая часть; таблица по программам — в PDF выше) |
| `rsu/uznemsanas-noteikumi-pamatstudijas-2026-27-rev1.pdf` | Uzņemšanas noteikumi RSU 2026./2027., iekšējais normatīvais akts 1-PB-9/36/2025 (01.12.2025) с поправками 1-PB-9/14/2026 (18.03.2026) и 1-PB-9/29/2026 (14.05.2026); 72 страницы, 1,35 МБ | [rsu.lv](https://www.rsu.lv/sites/default/files/imce/Dokumenti/noteikumi/uznemsanas_noteikumi_pamatstudijas_2026_2027_rev1.pdf) | 2026-09-20 | 18 (`pipeline/src/formulas_rsu.py`) |
| `lbtu/uznemsanas-noteikumi-pamatstudijas-2026-27-arce-12052026.pdf` | Uzņemšanas noteikumi pamatstudijās, ņemot vērā CE rezultātus 2026./2027., Senāta lēmums Nr. 12-62 (12.11.2025), редакция от 12.05.2026; 8 страниц, 418 КБ | [lbtu.lv](https://www.lbtu.lv/sites/default/files/2026-05/Uznemsanas_noteikumi_pamatstudijas_2026_2027_arCE_12052026.pdf) | 2026-09-20 | 0 — разбор заблокирован, см. WORKPLAN |
| `du/uznemsanas-noteikumi-pamatstudijas-2026-27.pdf` | Uzņemšanas noteikumi pilna un nepilna laika pamatstudijām 2026., Senāta protokols Nr. 15 (21.10.2025), grozījumi 11.06.2026; 7 страниц, 466 КБ | [du.lv](https://du.lv/wp-content/uploads/2026/06/2026_Uznem_not_pilna_nep_laika_pamatstudijam.pdf) | 2026-09-20 | 0 — заблокировано, см. WORKPLAN |
| `du/studiju-iespejas-pamatstudijas-2026-27-08-2026.pdf` | DU «Studiju iespējas» 2026: коэффициенты по программам; grozījumi до 05.08.2026 (protokols Nr. 10); 10 страниц, 595 КБ | [du.lv](https://du.lv/wp-content/uploads/2026/08/Stud_iesp_pil_nep_laika_pamatstudijam_08_2026.pdf) | 2026-09-20 | 0 — заблокировано, см. WORKPLAN |
| `rtu/uznemsanas-noteikumi-pamatstudijas-2027-28.html` | Uzņemšanas noteikumi īsā cikla un pirmā cikla studiju programmās 2027./2028., Senāta protokollēmums Nr. 707 (23.11.2026). PDF у РТУ нет | [rtu.lv](https://www.rtu.lv/lv/studijas/uznemsana/uznemsanas-noteikumi/uznemsanas-noteikumi-pamatstudijas) | 2026-12-12 | 18 черновиков |
| `rtu/uznemsanas-noteikumi-pamatstudijas-2026-27.html` | Uzņemšanas noteikumi īsā cikla un pirmā cikla studiju programmās 2026./2027., Senāta protokollēmums Nr. 697 (24.11.2025). **PDF у РТУ нет**, текст опубликован только страницей | [rtu.lv](https://www.rtu.lv/lv/studijas/uznemsana/uznemsanas-noteikumi/uznemsanas-noteikumi-pamatstudijas) | 2026-09-20 | 2 |
| `juridiska-koledza/uznemsanas-noteikumi-2026-27.html` | Juridiskās koledžas 2026./2027. studiju gada uzņemšanas noteikumi, JK Domes sēde 19.09.2024, prot. Nr. 3-01/118 (так написано в самом документе). Страница сайта, PDF нет | [jk.lv](https://jk.lv/uznemsana/uznemsana/uznemsanas-noteikumi/) | 2026-10-22 | 0 — требования (`requirements_private.py`) |
| `psmk/uznemsanas-noteikumi-2026-27.pdf` | LU P. Stradiņa medicīnas koledžas uzņemšanas noteikumi 2026./2027., padomes sēde 13.11.2025, prot. Nr. 6 | [psk.lu.lv](https://psk.lu.lv/uznemsanas-noteikumi) | 2026-10-22 | 0 — требования |
| `rnu/uznemsanas-noteikumi-2026-27.pdf` | Rīgas Ziemeļvalstu augstskolas uzņemšanas noteikumi 2026./2027., Senāta sēde 25.11.2025, prot. Nr. 8-25 | [rnu.lv](https://rnu.lv/wp-content/uploads/2026/07/RZA_Uznemsanas_noteikumi_2026_2027.pdf) | 2026-10-22 | 0 — требования |
| `bsa/uznemsanas-noteikumi-2026-27.pdf` | BSA uzņemšanas noteikumi un imatrikulācijas kārtība 2026./2027., Senāta sēde 14.10.2025, prot. Nr. 172, grozījumi 14.04.2026, prot. Nr. 173 | [bsa.edu.lv](https://bsa.edu.lv/docs/admission/uznemsanas_noteikumi_BSA_2026_27.pdf) | 2026-10-22 | 0 — только тип отбора (какие ЦЭ, документ не говорит) |
| `via/uznemsanas-noteikumi-pamatstudijas-2026-27.pdf` | Uzņemšanas noteikumi Vidzemes Augstskolā bakalaura un maģistra studiju programmās 2026./2027., Senāta lēmums Nr. 2025/8/1.1. (27.11.2025), grozījumi 2026/2/1.1., 2026/3/1.1., 2026/5/1.1. (līdz 30.04.2026) | [va.lv](https://va.lv/uznemsana-2026/uznemsanas-noteikumi) | 2026-10-23 | 0 — требования (`requirements_private.py`) |
| `via/uznemsanas-noteikumi-2027-28.pdf` | Uzņemšanas noteikumi Vidzemes Augstskolā bakalaura un maģistra studiju programmās 2027./2028. akadēmiskajā gadā, Senāta lēmums Nr. 2026/11/1.1. (25.11.2026), 13 стр. | прислал владелец 2026-12-06 (сайт va.lv закрыт для ИИ-агентов); страница правил — [va.lv](https://va.lv/uznemsana-2026/uznemsanas-noteikumi) | 2026-12-06 | 7 — требования (`requirements_private.py`), подтверждены 2026-12-06 |
| `riseba/uznemsanas-noteikumi-2026-27.pdf` | RISEBA Uzņemšanas noteikumi 2026./2027. (NT0002-42), Senāta sēde 12.11.2025, prot. Nr. 25/1.1-7/12 | [riseba.lv](https://riseba.lv/nac-studet/uznemsanas-noteikumi/) | 2026-10-23 | 0 — требования (`requirements_private.py`) |
| `bsa/uznemsanas-noteikumi-2027-28.pdf` | BSA uzņemšanas noteikumi un imatrikulācijas kārtība 2027./2028., Senāts 08.12.2026, prot. Nr. 177 | [bsa.edu.lv](https://bsa.edu.lv/docs/admission/uznemsanas_noteikumi_BSA_2027_28.pdf) | 2026-12-16 | 2 срока — подтверждены |
| `lbtu/uznemsanas-noteikumi-pamatstudijas-2027-28-stg-15122026.pdf` | LBTU Uzņemšanas noteikumi pamatstudijās 2027./2028., Senāts 11.11.2026, Nr. 12-112, редакция от 15.12.2026 | [lbtu.lv](https://www.lbtu.lv/sites/default/files/2026-12/Uznemsanas_noteikumi_pamatstudijas_2027_2028_stg_15122026.pdf) | 2026-12-16 | 0 — сверка с редакцией 11.11 |
| `bvk/uznemsanas-noteikumi-2026-27.pdf` | SIA «Biznesa vadības koledža» uzņemšanas noteikumi 2026./2027., Padomes sēde 06.10.2025, prot. Nr. VAD 4-02/06.10.2025 | [bvk.lv](https://www.bvk.lv/uznemsana/) | 2026-10-25 | 0 — требования |
| `rbk/uznemsanas-noteikumi.pdf` | Uzņemšanas noteikumi un imatrikulācija Rīgas Būvniecības koledžā, iekšējie noteikumi Nr. 2024_01-13/13.1 (Domes sēde 15.10.2024, prot. nr. 4) — без указания года | [rck.lv](https://www.rck.lv/augstaka-izglitiba/uznemsana/) | 2026-10-25 | 0 — требования |
| `rbk/uznemsana-ziema-2026-27.html` | Страница приёма RBK: зимний набор на «Būvniecība», 15.12.2026–15.01.2027 | [rck.lv](https://www.rck.lv/augstaka-izglitiba/uznemsana/) | 2026-12-12 | 1 срок — черновик |
| `rtu/ziemas-uznemsana-2027.txt` | Текст страницы RTU о зимнем приёме 2027 | [rtu.lv](https://www.rtu.lv/lv/studijas/uznemsana/ziemas-uznemsana) | 2026-12-13 | 2 срока — подтверждены |
| `rsu/ziemas-uznemsana-2027.txt` | Текст страницы RSU о приёме: зимний приём 2027 на «Māszinības» | [rsu.lv](https://www.rsu.lv/uznemsana-pamatstudiju-programmas) | 2026-12-15 | 1 срок — подтверждён |
| `rai/uznemsana-ziema-2027.txt` | Текст страницы приёма RAI | [rai.lv](https://rai.lv/news/uznemsana/) | 2026-12-13 | 1 срок — подтверждён |
| `riseba/ziemas-uznemsana-2026-27.txt` | Текст страницы зимнего приёма RISEBA со списком программ | [riseba.lv](https://riseba.lv/nac-studet/ziemas-uznemsana-2026-2027/) | 2026-12-13 | 1 срок — подтверждён |
| `gfk/uznemsana-ziema-2027.txt` | Текст страницы приёма GFK | [koledza.lv](https://www.koledza.lv/index.php/lv/uznemsana) | 2026-12-13 | 1 срок — подтверждён |
| `hotel-school/uznemsanas-noteikumi-2026-27.pdf` | HOTEL SCHOOL uzņemšanas noteikumi īsā cikla programmā 2026./2027. | [hotelschool.lv](https://hotelschool.lv/wp-content/uploads/2025/11/Uznemsanas_noteikumi_VPO_2026_2027.pdf) | 2026-12-13 | 1 срок — подтверждён |
| `r1mk/uznemsanas-noteikumi-2026-27.html` | LU Rīgas 1. medicīnas koledžas uzņemšanas noteikumi īsā cikla programmās 2026./2027., domes lēmums Nr. 40 (06.11.2025); страница сайта | [rmk1.lv](https://www.rmk1.lv/lv/studiju-iespejas/ieraksts/pirma-limena-profesionalas-augstakas-izglitibas-uznemsanas-noteikumi/) | 2026-10-25 | 0 — требования |
| `vpk/uznemsanas-noteikumi-2026-27.docx` | Uzņemšanas noteikumi Valsts policijas koledžā 2026./2027., iekšējie noteikumi Nr. 1.4-19 (28.11.2025), grozījumi Nr. 1.4-4 (02.06.2026) | [policijas.koledza.gov.lv](https://www.policijas.koledza.gov.lv/lv/uznemsanas-noteikumi-0) | 2026-10-25 | 0 — требования |
| `jvlma/uznemsanas-noteikumi-makslas-2026-27.docx`, `jvlma/uznemsanas-noteikumi-izglitiba-2026-27.docx` | JVLMA uzņemšanas noteikumi virzienos «Mākslas» un «Izglītība un pedagoģija» 2026./2027., Senāts 05.11.2025 prot. nr. 8, grozījumi 17.06.2026 prot. nr. 9 | [jvlma.lv](https://www.jvlma.lv/studijas/uznemsana) | 2026-10-25 | 0 — требования, тип отбора |
| `lt-migration/AR_2027-01-01.pdf` | Lietuvos Respublikos įstatymas dėl užsieniečių teisinės padėties Nr. IX-2206, **suvestinė redakcija nuo 2027-01-01**; 2 МБ. Не формула — источник страницы «путь ВНЖ» Литвы (`docs/checks/STUDENT-PERMIT-SOURCES-LT.md`) | e-tar.lt (скачал владелец: сайты закрыты от автоматического доступа) | 2026-11-19 | 0 |
| `lama-bpo/lurk-kb-principai-2027.pdf` | Решение LURK № 2026-10-01 (30.10.2026): принципы конкурсного балла университетов Литвы на **2027** год; 9 страниц, 325 КБ. Не формула латвийского вуза — сверка литовского расчёта (`docs/checks/LT-PHASE3-SCORE-RULES.md`, раздел 7) | [lamabpo.lt](https://lamabpo.lt/wp-content/uploads/2026/11/2027-universitetu-KB-sudarymo-principai-LURK-nutarimas-2026-10-30_IZ_.pdf) | 2026-12-05 | 0 |

## Что из этого следует

- **LU: формулы разобраны из PDF 2026/27** программой
  `pipeline/src/formulas_lu.py` (47 из 65 блоков документа; остальные — в
  отчёте запуска с причинами). Формулы 2025/26 закрыты. Правила на 2027/28
  вузы обязаны опубликовать **до 30 ноября 2026**: в декабре скрипт
  запускается на новом документе (путь и номера — константы в файле).
  Подтверждать формулы имеет смысл после этого, а не сейчас.
- **Ventspils: копия новее, чем формулы.** Формулы посеяны с версии до двух
  поправок; совпадают ли коэффициенты с текущей версией, проверяет человек
  при подтверждении.
- **РТУ**: копия — сохранённая страница; при смене правил её надо
  сохранить заново с новой датой.

## Как добавить или обновить документ

1. Скачать файл в `docs/source-documents/<вуз>/`, имя — по образцу выше (год
   правил в имени).
2. В `pipeline/src/seed_formulas.py` (или в разборщике документа, как `formulas_lu.py` / `formulas_rsu.py`) заведите `source_protocol(...)` с номером,
   датой версии (у документа с поправками — дата последней), путём и датой
   получения.
3. `python src/seed_formulas.py` — хэш посчитается, протокол запишется.
4. Очередь `/verification` покажет, чего ещё не хватает.
