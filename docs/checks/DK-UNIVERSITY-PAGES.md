# Дания: страницы вузов — можно ли читать и где плата

Собрано 2026-12-05. Это пункт «Описания, язык обучения и плата — со страниц
вузов» из `docs/checks/DK-PHASE0-SOURCES.md`, раздел 5. По плану
(`docs/PLAN-NORDIC-2027.md`) страницы датских вузов разбираем в январе.

## 1. Кого читать

Головные учреждения у открытых программ каталога `Kot_Opslagsark_v2` (подсчёт
моим скриптом по ответу интерфейса от 2026-11-30): **33**. Из них
программы на английском есть у **19** (170 программ). Восемь крупнейших дают
80 % всех программ. *Исправлено 2026-12-05: в первой версии здесь стояло
«25» — ошибка подсчёта; та же ошибка была в опроснике и в `CLAUDE.md`.*

## 2. robots.txt (прочитано мной 2026-12-05)

Сайты сопоставлены с учреждениями мной (по названию); у Erhvervsakademi
København — `ek.dk` (слияние KEA и Cphbusiness).

**Итог: ни один сайт не закрыт ни для всех роботов, ни отдельно для
ClaudeBot / anthropic-ai.** Закрыты только служебные папки CMS. У четырёх
`robots.txt` нет вовсе (ответ 404 или нет ответа) — это значит «без
ограничений», но читать вежливо, с паузой.

| Учреждение | Программ (англ.) | Сайт | Что закрыто |
|---|---|---|---|
| Aarhus Universitet | 110 (8) | au.dk | `robots.txt` нет (404) |
| Aalborg Universitet | 100 (13) | aau.dk | ничего |
| Syddansk Universitet | 97 (19) | sdu.dk | служебное |
| UCL | 91 (9) | ucl.dk | служебное |
| VIA University College | 88 (17) | via.dk | служебное и **папки PDF `/-/media/VIA/uddannelser/`** |
| Københavns Professionshøjskole | 82 (1) | kp.dk | ничего |
| Københavns Universitet | 78 (0) | ku.dk | поиск и **все адреса с параметрами `?…=…`** |
| UC Nordjylland | 77 (13) | ucn.dk | служебное, поиск |
| Erhvervsakademi København | 74 (19) | ek.dk | служебное |
| Absalon | 72 (3) | phabsalon.dk | служебное |
| Zealand | 72 (15) | zealand.dk | ничего |
| Erhvervsakademi Dania | 61 (6) | eadania.dk | ничего |
| DTU | 56 (5) | dtu.dk | служебное, `/upload/` |
| UC Syddanmark | 44 (0) | ucsyd.dk | служебное |
| Syddansk Erhvervsakademi | 36 (9) | easv.dk | служебное |
| Erhvervsakademi Aarhus | 32 (9) | eaaa.dk | служебное |
| IBA Kolding | 23 (6) | iba.dk | служебное, поиск |
| CBS | 22 (11) | cbs.dk | служебное |
| Erhvervsakademi MidtVest | 20 (0) | eamv.dk | служебное |
| Roskilde Universitet | 10 (3) | ruc.dk | служебное |
| ITU | 4 (2) | itu.dk | служебное |
| Kgl. Akademi (архитектура, дизайн) | 6 (2) | kglakademi.dk | служебное |
| SIMAC, DMJX, Teknika, MARTEC, Aarhus и Fredericia Maskinmesterskole, Pharmakon, Designskolen Kolding | 1–7 каждое, на английском 0 | свои | ничего или служебное |
| Campus Bornholm, Den Frie Lærerskole, Arkitektskolen Aarhus | 1–2 каждое | свои | `robots.txt` нет |

Что из этого следует для сборщика:
- у KU нельзя ходить по адресам с параметрами — брать страницы программ по
  чистым адресам;
- у VIA PDF из папки программ закрыты — плату брать со страниц, не из PDF
  этой папки (общий PDF платы лежит на `en.via.dk` в другой папке, см. ниже).

## 3. Плата за обучение

- **Для граждан ЕС/ЕЭЗ и Швейцарии обучение бесплатное** — то есть для
  наших балтийских абитуриентов. Вузы пишут о плате только для остальных:
  «Students from outside EU/EEA countries are required to pay tuition fees»
  (AAU) [поиск].
- Для иностранцев вне ЕС каждый вуз публикует плату по-своему [поиск
  2026-12-05]:
  - Aarhus Universitet — одна таблица на все бакалаврские программы, PDF
    [«Tuition Fee Bachelor 2026-2027»](https://bachelor.au.dk/fileadmin/ingen_mappe_valgt/_default/Tuition_Fee_Bachelor_2026-2027.pdf),
    евро в год (по выдаче — например, 13 000–17 300). Сбор за заявление —
    150 евро. Для заявлений после 1 ноября 2026 правила для платящих
    менялись — деталей в выдаче нет;
  - VIA — PDF [«tuition-fees-2026-2027»](https://en.via.dk/-/media/VIA-EN/programmes/bachelor/admissions/Documents/tuition-fees-2026-2027.pdf)
    на `en.via.dk` (`robots.txt` английского сайта не проверял);
  - SDU — плата **на странице каждой программы**; сбор за заявление —
    200 евро с набора сентября 2026;
  - AAU — страница [«Finance and fees»](https://www.en.aau.dk/education/apply/bachelor/finance-and-fees);
    таблица по программам в выдаче нашлась только для магистратуры.
  - Стипендий и освобождения от платы у бакалавров AAU и AU нет.
- Диапазон по сводкам — примерно 6 000–17 300 евро в год [поиск,
  study.eu, без даты] — не для карточки, только для оценки.

**Вывод.** Для балтийского абитуриента блок стоимости в Дании простой:
«обучение бесплатное для граждан ЕС» плюс жильё и жизнь (а это уже
отдельная задача). Плата для иностранцев вне ЕС — 19 учреждений, у каждого
свой формат (PDF-таблица, страница программы, общая страница); собирать её —
только руками, раз в год. Решение владельца 2026-12-05 — **все 19**
(`NORDIC-QUESTIONS-2026-12-05.md`, вопрос 4).

## 3а. Источник платы по учреждениям (поиск 2026-12-05)

Только выдача поиска — страницы сам не открывал; цифры ниже не для карточки,
а чтобы понять формат. Цифры — на набор 2026 года.

| Учреждение | Англ. | Где плата | Формат | Что видно в выдаче |
|---|---|---|---|---|
| SDU | 19 | [tuition-fees](https://www.sdu.dk/en/uddannelse/bachelor/bachelor-admission/tuition-fees) + страница программы | на странице каждой программы | сбор 200 € |
| EK (KEA + Cphbusiness) | 19 | [For ikke-EU-ansøgere](https://www.ek.dk/videregaaende-uddannelser/ansoegere/for-ikke-eu-ansoegere) | общая страница (дат.) | — |
| VIA | 17 | [Admissions – Non-EU](https://en.via.dk/programmes/bachelor/admissions-non-eu), [PDF 2026/27](https://en.via.dk/-/media/VIA-EN/programmes/bachelor/admissions/Documents/tuition-fees-2026-2027.pdf) | PDF-таблица | сбор 1 125 DKK |
| Zealand | 15 | [брошюра PDF](https://www.zealand.dk/wp-content/uploads/2026/09/International-brochure_DONE.pdf) | брошюра; отдельной страницы платы поиск не нашёл | «большинство вне ЕС платят» |
| AAU | 13 | [Finance and fees](https://www.en.aau.dk/education/apply/bachelor/finance-and-fees) | общая страница | освобождений и стипендий нет |
| UCN | 13 | не найдено поиском | — | — |
| CBS | 11 | [International applicants](https://cbs.dk/en/study/bachelor/admission/how-to-apply/international-applicants) | общая страница, одна ставка | 6 500 € за семестр; сбор 200 € |
| UCL | 9 | [Full degree students](https://www.ucl.dk/international/practical-information/full-degree-students) | общая страница | — |
| Erhvervsakademi Aarhus | 9 | [Non-EU ansøgere](https://www.eaaa.dk/videregaende-uddannelser/ansog-om-optagelse/non-eu-ansogere/) | общая страница (дат.) | — |
| Syddansk Erhvervsakademi | 9 | [s-e-a.dk/international](https://www.s-e-a.dk/international) | не ясно | сайт теперь `s-e-a.dk` — `robots.txt` проверить |
| Aarhus Universitet | 8 | [PDF 2026-2027](https://bachelor.au.dk/fileadmin/ingen_mappe_valgt/_default/Tuition_Fee_Bachelor_2026-2027.pdf) | PDF-таблица на все программы | 13 000–17 300 € в год; сбор 150 € |
| Dania | 6 | не найдено поиском | — | — |
| IBA Kolding | 6 | на странице каждой программы | страница программы | **часть программ платная и для ЕС**: двойной диплом — 75 000 DKK за 1-й год вне ЕС / 48 100 DKK для ЕС; BSc International Business Management — 225 000 DKK за курс для всех |
| DTU | 5 | [General Engineering: fees](https://www.dtu.dk/english/education/undergraduate/general-engineering/admission-and-deadlines/fees-funding-and-permits) | страница программы | 15 000 € в год; сбор 100 € |
| Absalon | 3 | [Information about fee](https://en.phabsalon.dk/full-degree/information-about-fee) | общая страница | — |
| RUC | 3 | [Step 4: fees](https://ruc.dk/en/step-4-application-fee-and-tuition-fees) | общая страница, по программам | — |
| ITU | 2 | [Non-European applicant](https://en.itu.dk/Programmes/BSc-Programmes/Applying-to-a-BSc-programme/Non-European-applicant) | общая страница, одна ставка | 8 250 € за семестр; сбор 150 € |
| Kgl. Akademi | 2 | не найдено поиском | — | — |
| KP | 1 | о плате — через страницу [вида на жительство](https://www.kp.dk/optagelse/udenlandsk-eksamen/opholdstilladelse/) | не ясно | — |

**Главное.**
- **«Бесплатно для ЕС» — не везде.** У IBA часть английских программ платная
  для всех (это программы вне госфинансирования). Значит, блок стоимости
  не может по умолчанию писать «бесплатно для граждан ЕС»: у каждой
  программы — своё значение, проверенное по странице.
- Сбор за заявление для вне-ЕС есть почти у всех: 100–200 €.
- Форматы: PDF-таблица (AU, VIA) — проще всего; одна ставка на вуз (CBS,
  ITU) — тоже просто; плата на странице каждой программы (SDU, IBA, DTU) —
  дольше всего. У UCN, Dania и Kgl. Akademi источник в январе искать на
  сайте вручную.
- У английских программ встречаются отдельные сроки для вне-ЕС (например,
  30 сентября у одной программы EK) — проверять на странице программы.

## 3б. Пилот: страницы программ по картам сайта (2026-12-05)

Как делал: карта сайта из `robots.txt` (карты сайта роботам открыты),
отбор адресов страниц программ, сопоставление с названиями английских
программ каталога по словам (моим скриптом; совпадение ≥ 50 % слов).
Сами страницы не открывал.

| Вуз | Англ. программ в каталоге | Страница нашлась автоматически | Остальные |
|---|---|---|---|
| SDU | 19 | 14 | 4 — в карте сайта только датские адреса (`/da/uddannelse/bachelor/…`), у части программ адрес по-датски (`produktudvikling-og-innovation`, `global-ledelse-og-design-af-produktionsnetvaerk`) — сопоставить вручную; 1 — экономика (HA) |
| CBS | 11 | 6 | 5 — страниц нет совсем (Business, Language and Culture; две Asian Language; Interkulturel markedskommunikation; Information Management) |
| VIA | 17 | 11 | 6 — страниц нет (Global Nutrition and Health, Value Chain Management ×2, Materials Science, Civil Engineering, Supply Engineering Water…) |

**Две находки.**
1. **Каталог `Kot_Opslagsark_v2` держит открытыми коды программ, которых,
   похоже, уже нет.** У CBS все пять программ без страницы — без строки и в
   итогах приёма 2026; у SDU — 4 из 5. Для университетов «нет страницы и
   нет строки в итогах» — сильный признак, что набора нет. Перед показом
   таких программ — проверять вручную; без подтверждения не показывать.
2. **Но у прикладных учреждений это правило не работает.** У EK, Zealand,
   UCN, UCL, IBA и Dania строки в итогах приёма нет **ни у одной**
   английской программы (0 из 68), а у VIA страница есть и у программ без
   строки. Значит, английские программы этих учреждений в «KOT hovedtal»
   не попадают (почему — не выяснял) — и признаком закрытия отсутствие
   строки у них не является. Блока «прошлый год» у них не будет.
   Всего строка в итогах есть у 47 из 170 английских программ.

**Оценка объёма на январь.** Автоматически сопоставляется примерно 2/3
программ (31 из 47 в пилоте). Остальные — вручную по сайту вуза, плюс
решение по каждой «программе без страницы». На 170 программ — грубо 6–8
часов ручной работы (по 2–3 минуты на программу), не считая платы.
У девяти учреждений карта сайта в `robots.txt` не объявлена (AU, AAU, UCN,
Absalon, Zealand, Dania, EAAA, ITU, Kgl. Akademi) — у них искать по меню
сайта или по типовому адресу `/sitemap.xml`.

## 4. Что не проверено

- Сопоставление «учреждение → сайт» — моё, по названию; у восьми крупных
  проверено тем, что `robots.txt` ответил.
- Плата 2027/28 ещё не опубликована (найдены таблицы 2026/27).
- Страницы программ сами не открывал — это январская работа.
