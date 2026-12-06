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
только руками, раз в год. Решение владельца 2026-12-05 — **все 19**, в тот же день сокращено до **16** (раздел 3в)
(`NORDIC-QUESTIONS-2026-12-05.md`, вопрос 4).

## 3а. Источник платы по учреждениям (поиск 2026-12-05)

Сначала заполнено по выдаче поиска; где стоит «прочитано 2026-12-05» —
сумма переписана со страницы учреждения. Цифры — на набор 2026 года
(ставки 2027/28 ещё не опубликованы): для карточки их перечитать в феврале.

| Учреждение | Англ. | Где плата | Формат | Что видно в выдаче |
|---|---|---|---|---|
| SDU | 19 | страница каждой программы, поле «Tuition fee (non-EU/EAA)» (прочитано 2026-12-05) | страница программы | 17 300 € в год — Artificial Intelligence, Computer Science, Electronics, Engineering Innovation and Business, Interactive Technology Engineering, Mechanical Engineering, Mechatronics, Software Engineering; 15 000 € в год — European Studies, Market and Management Anthropology; первый год вперёд; сбор 200 € (по поиску) |
| EK (KEA + Cphbusiness) | 19 | [For ikke-EU-ansøgere](https://www.ek.dk/videregaaende-uddannelser/ansoegere/for-ikke-eu-ansoegere) | общая страница (дат.) | — |
| VIA | 17 | [PDF 2026/27](https://en.via.dk/-/media/VIA-EN/programmes/bachelor/admissions/Documents/tuition-fees-2026-2027.pdf) (скачан с согласия владельца, прочитано 2026-12-05) | PDF-таблица по семестрам | в DKK, евро — справочно: Software Technology Eng., Climate and Supply Eng., Architectural Technology — 61 500 DKK за семестр, в семестр практики 12 500, всего 381 500 DKK; AP Construction Technology — 221 500 DKK; AP Design, Technology and Business — 225 500 DKK, top-up Design and Business — 163 000 DKK; Character Animation и Computer Graphic Arts — 372 500 DKK, Graphic Storytelling — 432 500 DKK; первый семестр — до 15 мая (инженерия, строительство) или 1 июня (дизайн, анимация); сбор 1 125 DKK (по поиску) |
| Zealand | 15 | [брошюра PDF](https://www.zealand.dk/wp-content/uploads/2026/09/International-brochure_DONE.pdf) | брошюра; отдельной страницы платы поиск не нашёл | «большинство вне ЕС платят» |
| AAU | 13 | [Finance and fees](https://www.en.aau.dk/education/apply/bachelor/finance-and-fees) (прочитано 2026-12-05) | общая страница, по программам | за учебный год 2026: Applied Industrial Electronics, Chemical Engineering and Biotechnology, Energy Engineering — 115 700 DKK; Economics and Business Administration — 55 600 DKK; первые два семестра — сразу, примерно за три месяца до начала; сбор 200 € |
| UCN | 13 | [Everything you need to know about admission](https://www.ucn.dk/english/education-and-programmes/full-degree-programmes/everything-you-need-to-know-about-admission/) (прочитано 2026-12-05) | общая страница, по программам | Architectural Technology: 6 921 € за семестр (1–5 и 7), 783 € за 6-й; Cybersecurity: 6 858 € (1–4 и 6), 783 € за 5-й, 3 429 € за 7-й; сбор 150 € |
| CBS | 11 | [Application and admission](https://www.cbs.dk/en/study-programmes/bachelor-programmes/application-and-admission) (старый адрес перенаправляет сюда; прочитано 2026-12-05) | общая страница, одна ставка | 6 500 € за семестр (13 000 € в год); или 49 000 DKK за семестр; сбор 1 500 DKK (200 €) |
| UCL | 9 | [Full degree students](https://www.ucl.dk/international/practical-information/full-degree-students) | общая страница | — |
| Erhvervsakademi Aarhus | 9 | [Tuition fees](https://www.baaa.dk/student-experience/practical-matters/tuition-fees/) на `baaa.dk` (ссылка со страницы [Non-EU ansøgere](https://www.eaaa.dk/videregaende-uddannelser/ansog-om-optagelse/non-eu-ansogere/); прочитано 2026-12-05) | общая страница, по программам | Multimedia Design (AP, 2 года) — 6 000 € за семестр, 24 000 € всего; Digital Concept Development (top-up, 1½ года) — 6 200 €, 18 600 € всего; курс 7,50 DKK за €; сбор 150 €, возвращается, если студент учится на 1 октября |
| Syddansk Erhvervsakademi | 9 | [Incoming full degree students](https://www.s-e-a.dk/international/incoming-full-degree-students) → PDF [«Tuition fees 2024-2027»](https://www.easv.dk/app/uploads/2023/12/Tuition-fees-2024-2027.pdf) (страница прочитана 2026-12-05; PDF скачан 2026-12-06 с согласия владельца — раздел 3з): AP-программы — 1-й семестр 7 500 €, 2-й 4 900 €, 2-й год 8 000 €, 5-й семестр Computer Science 2 000 € | PDF-таблица | на портале министерства Study in Denmark у Computer Science (Эсбьерг) — 3 900 € за семестр ([страница](https://studyindenmark.dk/portal/business-academy-southwest/esbjerg/computer-science-esbjerg)), но она ссылается на таблицу 2017–2021 — считать устаревшим; сумму брать из PDF 2024–2027 |
| Aarhus Universitet | 8 | [PDF 2026-2027](https://bachelor.au.dk/fileadmin/ingen_mappe_valgt/_default/Tuition_Fee_Bachelor_2026-2027.pdf) (скачан с согласия владельца, прочитано 2026-12-05) | PDF-таблица на все программы, сумма в год | английские: Computer Science, Data Science, IT Product Development — 17 300 € в год; Economics and Business Administration (Орхус и Хернинг) — 13 000 €; Cognitive Science — 13 000 € (с 2027 переходит на датский); сбор 150 € (по поиску) |
| Dania | 6 | [Cyber Security](https://eadania.com/programmes/our-english-taught-programmes/cyber-security/) (прочитано 2026-12-05) | страница программы | 7 500 € за семестр (1–5), 1 000 € и 4 000 € за 6-й и 7-й, всего 42 500 €; предоплата 15 000 €; сбор 150 € |
| IBA Kolding | 6 | [BSc in International Business Management](https://iba.dk/international/bachelor/bsc-in-international-business-management/) (прочитано 2026-12-05) | страница программы | **платно для всех**, вне подачи `optagelse.dk` (диплом Coventry University): BSc IBM — 225 000 DKK за курс, старт 06.09.2027, срок вне ЕС 01.03.2027, ЕС — 01.07.2027; top-up BA International Business — 75 000 DKK (набор 2026); BSc Informatics — «will not be offered from 2026»; сбор за заявление — у всех |
| DTU | 5 | [General Engineering: fees](https://www.dtu.dk/english/education/undergraduate/general-engineering/admission-and-deadlines/fees-funding-and-permits) (прочитано 2026-12-05) | страница программы | 15 000 € в год, платится по семестрам (7 500 €); сбор 100 € до 15 марта, при зачислении вычитается из первой оплаты |
| Absalon | 3 | [Information about fee](https://en.phabsalon.dk/full-degree/admission-and-fee/information-about-fee) (прочитано 2026-12-05) | общая страница, по программам | английские: BEng Biotechnology и BEng Robot Systems — 81 578,14 DKK (≈10 877 €) за семестры 1–5 и 7, 10 833,75 DKK за 6-й, всего 500 302,58 DKK; с набора сентября 2026 первый год — вперёд; залог при заявлении 3 750 DKK |
| RUC | 3 | [Step 4](https://ruc.dk/en/step-4-application-fee-and-tuition-fees) (прочитано 2026-12-05) | общая страница, по программам | набор с сентября 2026: Global Humanities и International Bachelor in Social Sciences — 5 000 € за семестр (30 000 € за курс); International Bachelor in Natural Sciences — 8 000 € (48 000 €); год вперёд; сбор 200 € (1 490 DKK) |
| ITU | 2 | [Non-European applicant](https://en.itu.dk/Programmes/BSc-Programmes/Applying-to-a-BSc-programme/Non-European-applicant) (прочитано 2026-12-05) | общая страница, одна ставка | для набора 2026: 8 250 € за семестр, 49 500 € за три года; сбор 150 €, при зачислении вычитается |
| Kgl. Akademi | 2 | [Tuition fee and scholarships](https://royaldanishacademy.com/en/tuitionfee) и [Tuition and Material Fee](https://royaldanishacademy.com/en/crafts-tuition-fee) (прочитано 2026-12-05) | общая страница, по направлениям | 2026/27: архитектура и дизайн 9 000 € за семестр, Crafts in Glass and Ceramics 11 000 € + плата за материалы для всех (осень 2026: 2 678 DKK керамика, 3 346 DKK стекло; суммы 2027 — в марте 2027); сбора за заявление нет; первый семестр — в течение 10 дней после предложения места |
| KP | 1 | [легаси-страница программы](https://www.kp.dk/en/study-at-kp/global-nutrition-and-health-legacy/) (прочитано 2026-12-05) | — | **набора нет**: Global Nutrition and Health — «The education has been closed down», последний набор осенью 2018; датская Nutrition and Health — «taught in Danish». Плату не собирать |

**Главное.**
- **«Бесплатно для ЕС» — не везде.** У IBA часть английских программ платная
  для всех (это программы вне госфинансирования). Значит, блок стоимости
  не может по умолчанию писать «бесплатно для граждан ЕС»: у каждой
  программы — своё значение, проверенное по странице.
- Сбор за заявление для вне-ЕС есть почти у всех: 100–200 €.
- Форматы: PDF-таблица (AU, VIA) — проще всего; одна ставка на вуз (CBS,
  ITU) — тоже просто; плата на странице каждой программы (SDU, IBA, DTU) —
  дольше всего. У UCN, Dania и Kgl. Akademi источник найден 2026-12-05
  (разделы 3г и 3д).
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
2. ~~Но у прикладных учреждений это правило не работает~~ — **неверно,
   исправлено в тот же день (раздел 3в)**. У EK, Zealand, UCN, UCL, IBA и
   Dania строки в итогах приёма нет ни у одной английской программы (0 из
   68) потому, что английского набора у них нет: сайты самих учреждений
   пишут, что программы закрыты или ведутся только по-датски. Всего строка
   в итогах есть у 47 из 170 английских программ.

**Оценка объёма на январь.** Автоматически сопоставляется примерно 2/3
программ (31 из 47 в пилоте). Остальные — вручную по сайту вуза, плюс
решение по каждой «программе без страницы». На 170 программ — грубо 6–8
часов ручной работы (по 2–3 минуты на программу), не считая платы.
У девяти учреждений карта сайта в `robots.txt` не объявлена (AU, AAU, UCN,
Absalon, Zealand, Dania, EAAA, ITU, Kgl. Akademi) — у них искать по меню
сайта или по типовому адресу `/sitemap.xml`.

## 3в. Остальные 16 учреждений: признак «английский» в каталоге устарел (2026-12-05)

Как делал: карты сайта 14 учреждений (у ITU и Kgl. Akademi карты нет —
страницы найдены поиском), то же сопоставление по словам, затем — страницы
со списком английских программ у каждой академии (прочитаны мной, `robots.txt`
их не закрывает; у `royaldanishacademy.com` и `eadania.com` ограничений нет).

**Главное: у бизнес-академий флаг `Engelsksproget` в каталоге министерства
держит программы, английского набора на которые давно нет.** Из 170
«английских» программ каталога по меньшей мере 68 на деле не набираются.

| Учреждение | «Англ.» в каталоге | Строка в итогах 2026 | Что пишет сайт учреждения (прочитано 2026-12-05) |
|---|---|---|---|
| EK | 19 | 0 | «Please note that our full degree programmes only are offered in Danish» — [ek.dk/english/about-us/programmes-at-ek](https://www.ek.dk/english/about-us/programmes-at-ek) |
| Zealand | 15 | 0 | Страницы английских программ: «This programme is closed for the time being» (проверены Computer Science и Service, Hospitality and Tourism Management; `zealand.dk` переадресует на `zealand.com`) |
| UCN | 13 | 0 | На английском полный бакалавр — только Architectural Technology and Construction Management и Cybersecurity, «NOW AVAILABLE» (новые) — [ucn.dk/english](https://www.ucn.dk/english/) |
| UCL | 9 | 0 | «We are not allowed to admit new students to the international Full Degree Programmes from 2022 and onwards» — решение правительства сократить англоязычные программы ([ucl.dk](https://www.ucl.dk/international/full-degree/full-degree-programmes)) |
| EAAA (Business Academy Aarhus) | 9 | 1 | На английском две программы: Multimedia Design (AP) и Digital Concept Development (top-up), у обеих **последний набор — август 2027** ([baaa.dk/programmes](https://www.baaa.dk/programmes)) |
| SEA (Syddansk Erhvervsakademi) | 9 | 2 | Computer Science и Multimedia Design в Эсбьерге — на английском, срок 5 июля 2027 ([s-e-a.dk](https://www.s-e-a.dk/uddannelser/computer-science)). Строка в итогах — ровно у этих двух |
| Dania | 6 | 0 | На английском с сентября 2027 — только новый бакалавр Cyber Security; шести программ каталога среди английских нет ([eadania.com/programmes](https://eadania.com/programmes/)) |
| IBA | 6 | 0 | На английском полный срок — BSc in International Business Management (и магистратуры); AP-программ каталога нет ([iba.dk](https://iba.dk/international/full-time-students/)) |

Для академий **строка в итогах приёма 2026 совпала с сайтом во всех восьми
случаях**: где строка есть — набор идёт, где нет — сайт пишет «закрыто» или
«только по-датски». Оговорки:
- **VIA** (профессиональная высшая школа): у Global Business Engineering и
  Mechanical Engineering строки нет, а страница живая — «International
  applicants must apply before 15 March at 12 noon». У VIA отсутствие строки
  набор не отменяет (почему — не выяснял).
- **Новые программы** (UCN Cybersecurity и Architectural Technology на
  английском, Dania Cyber Security) строки иметь не могут — набора в 2026
  не было.
- Абсалон: на сайте есть страница «Leisure management er flyttet til Zealand»
  — код Absalon в каталоге, видимо, устарел.

Университеты, строки у английских программ: SDU 15/19, CBS 6/11, VIA 5/17,
AAU 4/13, AU 6/8, DTU 1/5, RUC 3/3, ITU 2/2, Kgl. Akademi 1/2, KP 0/1,
Absalon 1/3. Страницы:
- **AU**: английских страниц бакалавриата в карте `au.dk` нет — они на
  отдельном сайте `bachelor.au.dk/en/…` (найдено поиском: Cognitive Science,
  Data Science). Поиск выдал и статью Omnibus о переводе Cognitive Science
  на датский — дату не проверил, в январе сверить.
- **AAU**: 9 из 13 по словам, но часть совпадений — страницы магистратуры
  (`/uddannelser/kandidat/…`); в январе проверять уровень.
- **DTU**: карта сайта — 452 вложенных карты, прочитано 60; страниц
  бакалавриата среди них нет. Искать с `dtu.dk/english/education`.
- **RUC** 3/3 и **ITU** 2/2 — страницы найдены
  ([ITU Data Science](https://en.itu.dk/Programmes/BSc-Programmes/Data-Science),
  [ITU GBI](https://en.itu.dk/Programmes/BSc-Programmes/Global-Business-Informatics));
  **Kgl. Akademi** — [Crafts in Glass and Ceramics](https://royaldanishacademy.com/en/programme/craft-glass-and-ceramics)
  (на `royaldanishacademy.com`, не `kglakademi.dk`).
- Исправление к разделу 3б: карта сайта объявлена в `robots.txt` у UCN и
  EAAA тоже; не объявлена у AU, AAU, Absalon, Zealand, Dania (у всех есть
  `/sitemap.xml`), ITU и Kgl. Akademi (нет).

**Что из этого следует.**
1. **Правило для сборщика**: «английская» программа датского каталога
   выводится, только если у неё есть строка в итогах приёма прошлого года
   **или** её набор подтверждён по странице учреждения. Иначе — не
   показывается. Без этого на сайте окажутся десятки закрытых программ.
2. **Январская работа меньше, чем казалось.** Проверять вручную нужно
   123 программы без строки, но у академий почти все отсекаются одной
   страницей учреждения (сделано выше для восьми). Реальных английских
   программ — порядка 50–60, а не 170. Оценка — 3–4 часа вместо 6–8.
3. **Плата (решение владельца 4).** У трёх из 19 учреждений (EK, UCL,
   Zealand) английского набора нет вовсе; у Dania — только новая программа с
   сентября 2027, у IBA — только BSc IBM, у UCN — две новые. Собирать плату
   у учреждений без набора незачем. **Решение владельца 2026-12-05: плату
   собирать у 16 учреждений**, где набор на английском подтверждён (без EK,
   UCL, Zealand).
4. В английской подаче 2027 года число программ, вероятно, ещё сократится:
   EAAA объявляет последний набор (реформа бизнес-академий). Каталог читать
   заново в феврале, перед выпуском Дании.

## 3г. Университеты: английский сайт против каталога, и потолок 2027 года (2026-12-05)

**Потолок на английские места с приёма 2027.** Объявление руководства
Орхуса от 7 июля 2026
([medarbejdere.au.dk](https://medarbejdere.au.dk/en/news-articles/news/artikel/au-maa-skrue-ned-for-det-engelsksprogede-studieoptag),
прочитано мной): из-за потолка на места для иностранцев при реформе
сектора AU сокращает английские места в бакалавриате с 436 до 272 «effective
from the 2027 summer admissions round»; Cognitive Science переводится на
датский, Economics and Business Administration в Орхусе — «a substantial
part». Потолок общий для датских университетов, поэтому **строка в итогах
приёма 2026 не гарантирует английский набор в 2027** — каждую английскую
программу сверять со страницей учреждения в феврале, когда откроется
подача (1 февраля).

| Вуз | «Англ.» в каталоге | Строка 2026 | Английский сайт (прочитано 2026-12-05) |
|---|---|---|---|
| AU | 8 | 6 | На `bachelor.au.dk/en/` — пять программ: Computer Science, Data Science, IT Product Development, Economics and Business Administration (Орхус и Хернинг); у всех строка есть. Cognitive Science (строка есть) — страница отвечает 404, переводится на датский. Marketing and Management Communication и Global Management and Manufacturing — страниц нет, строк нет. `robots.txt` у `bachelor.au.dk` нет |
| DTU | 5 | 1 | «DTU currently offers one English-taught full degree BSc programme in General Engineering»; все BEng — «taught exclusively in Danish» ([dtu.dk](https://www.dtu.dk/english/education/undergraduate)). Строка — ровно у General Engineering |
| AAU | 13 | 4 | В карте `en.aau.dk` пять бакалаврских страниц: четыре программы со строкой (Applied Industrial Electronics, Chemical Engineering and Biotechnology, Energy Engineering — Эсбьерг; Economics and Business Administration) и Language and International Studies, English (строки нет). Robotics, Medialogy, Art and Technology и др. — страниц нет |

**Сколько остаётся.** Сложив разделы 3б–3г: из 170 «английских» программ
каталога на английском реально набирают порядка **45–55** (точное число —
после февральской сверки). Страница для этих программ уже найдена почти у
всех.

**Плата у UCN и Dania найдена** (таблица раздела 3а): у обоих — по
семестрам, для граждан ЕС бесплатно. У Kgl. Akademi — раздел 3д.

## 3д. Королевская академия, VIA, CBS и SDU — что осталось (2026-12-05)

**Kgl. Akademi — плата найдена** (таблица раздела 3а). `robots.txt` у
`royaldanishacademy.com` нет (404). Ставка выросла: 2025/26 — 8 000 € за
семестр, 2026/27 — 9 000 € (архитектура, дизайн); у Crafts in Glass and
Ceramics — 10 000 € → 11 000 € и плата за материалы, которую платят все,
включая граждан ЕС. Значит, у этой программы «бесплатно для ЕС» писать
нельзя — только «обучение бесплатно, материалы — N DKK за семестр».

**VIA — у каких программ нет строки и почему.** Список английских программ
на `en.via.dk/programmes/bachelor` подгружается скриптом; полный перечень взят
из карты `en.via.dk/sitemap.xml` (`robots.txt` закрывает только служебные
папки и PDF в `/-/media/VIA/…`). Английских страниц бакалавриата — 16
(вместе с top-up и специализациями). Сверка с каталогом:

| Код | Программа | Строка 2026 | Страница |
|---|---|---|---|
| 49315, 49317 | Global Business Engineering (Хорсенс, Орхус) | нет | [есть](https://en.via.dk/programmes/bachelor/global-business-engineering): только Хорсенс, старт в августе, срок для иностранного аттестата 15 марта |
| 49425 | Mechanical Engineering, Хорсенс | нет | [есть](https://en.via.dk/programmes/bachelor/mechanical-engineering): старт в августе, срок 15 марта |
| 47650 | Graphic Storytelling, Виборг | нет | адрес в карте есть, страница пустая (только меню) |
| 41175 | Architectural Technology, Орхус | нет | общая страница программы; кампус Орхус не назван — вероятно, только Хорсенс (строка есть у 41165) |
| 45215, 44310, 44315, 49205, 49410, 49707, 79465 | Global Nutrition, Value Chain ×2, Materials Science, Civil Eng., Supply Eng. Water, Marketing Mgmt | нет | страниц нет — набора, по-видимому, нет |
| — | Software Cybersecurity, Software XR (Виборг) | — | страницы есть, в каталоге своих кодов нет (специализации Software Technology; у Cybersecurity старт в феврале 2028) |

Почему у живых GBE и Mechanical нет строки, не выяснено (в таблице платы
2026/27 их тоже нет — раздел 3ж): в итогах 2026 нет
даже строки «Ikke oprettet» (так помечены программы, которые не открылись
из-за малого числа заявлений; у VIA их несколько, например датская
«maskinteknologi» в Хорсенсе). Похоже, в 2026 году эти коды не
участвовали в подаче. Правило сборщика (раздел 3в) их покрывает: набор
подтверждён страницей — программа выводится. В феврале — проверить, есть
ли они в подаче 2027 на `optagelse.dk`.

**CBS — пять программ без строки закрыты.** Страница CBS «Previously offered
programmes» ([cbs.dk](https://www.cbs.dk/en/about-cbs/organisation/alumni/previously-offered-programmes),
прочитано 2026-12-05) называет последний год набора: Business, Language and
Culture — 2024; Interkulturel markedskommunikation — 2018; Information
Management — 2017; Business, Asian Language and Culture — 2017. Два кода
«International Business in Asia» (японский, китайский): строки нет, старый
адрес страницы программы ведёт на чужую страницу — считать закрытыми.
У CBS в 2027 — шесть английских программ (все со строкой), если их не
затронет потолок.

**SDU — две из четырёх программ без строки теперь датские.** По карте сайта
адреса `global-ledelse-og-design-af-produktionsnetvaerk` (GMM) и
`produktudvikling-og-innovation` ведут на датские страницы («Diplomingeniør i
global ledelse…», «Civilingeniør i produktudvikling og innovation»), слова
«engelsk» на них нет. Economics and Business Administration, Odense
(Business management) и Economics and IT, Slagelse — страниц не нашёл.
Считать все четыре без английского набора; в феврале проверить по подаче.

**Итог по Дании после 3в–3д:** страница с платой известна у 15 из 16
учреждений; у KP источник неясен (одна программа, язык тоже неясен). Суммы
прочитаны со страниц у UCN, Dania и Kgl. Akademi; у DTU, ITU, CBS, AAU, RUC,
Absalon и EAAA — дописаны в тот же день (раздел 3а). SDU и IBA — тоже
(раздел 3е). AU и VIA — из PDF
(раздел 3ж). SEA — из PDF 2024–2027 (скачан 2026-12-06, раздел 3з),
KP — набора нет (раздел 3з). Число реальных английских программ —
по-прежнему 45–55; окончательно — в феврале.

## 3е. SDU и IBA: плата со страниц программ (2026-12-05)

**SDU.** У каждой английской программы на странице `sdu.dk/en/uddannelse/bachelor/…`
есть поле «Tuition fee (non-EU/EAA)» (в данных страницы — `TuitionFee`), так
что сборщику не нужно разбирать текст: 17 300 € в год у восьми инженерных и
IT-программ, 15 000 € у European Studies и Market and Management
Anthropology. Прочитано 10 страниц; у Economics and Business Administration
(Сённерборг, Global business relationships — строка 2026 есть) английскую
страницу не нашёл — в январе.

**IBA — английский бакалавриат вне общей подачи.** Все английские программы
IBA (BSc in International Business Management, top-up BA International
Business, двойной диплом Business Management across Europe) — дипломы
Coventry University, заявление подаётся прямо в IBA, а не через
`optagelse.dk`, и платят все, включая граждан ЕС. В каталоге министерства
их нет — шесть «английских» AP-кодов IBA в каталоге набора не имеют
(раздел 3в). Из каталога министерства их не взять.
**Решение владельца 2026-12-05: такие программы показываем.** Источник —
страница учреждения (не `Kot_Opslagsark_v2`); на карточке — «заявление
подаётся прямо в учреждение», свой срок подачи и плата для всех, без
«бесплатно для ЕС». Для сборщика это второй, ручной путь каталога Дании:
перечень программ вне общей подачи ведётся вручную и раз в год сверяется
со страницей учреждения. Сейчас в нём три программы IBA (BSc IBM — набор
2027 подтверждён страницей; top-up и двойной диплом — сроки на 2026, в
феврале перечитать). BSc Informatics: «will not be offered from 2026».
У остальных 15 учреждений программ вне общей подачи пока не встречал —
не искал специально; в январе при сверке страниц отмечать.

## 3ж. PDF платы AU и VIA (2026-12-05, скачаны с согласия владельца)

Оба файла — таблицы на 2026/27; суммы перенесены в таблицу раздела 3а.

- **AU.** Ставка зависит от факультета: гуманитарные и экономические (ARTS,
  BSS) — 13 000 € в год, естественные, технические и медицинские (NAT,
  TECH, HEALTH) — 17 300 €. **Ловушка для сборщика:** `pdftotext -layout`
  на первой странице сдвигает колонку суммы на строку вниз (у Antropologi
  выходит пусто, у Computer Science — 13 000 вместо 17 300); режим `-raw`
  даёт верные строки — они сходятся с правилом по факультетам. Суммы из
  этой таблицы сверять с правилом или со страницей программы.
- **VIA.** Плата по семестрам в DKK (евро в скобках — справочно, по курсу
  VIA). В семестр практики плата меньше (12 500 DKK вместо 61 500). **Global
  Business Engineering и Mechanical Engineering в таблице 2026/27 нет** —
  это сходится с отсутствием их строк в итогах приёма 2026 (раздел 3д): в
  2026 году набора не было, а страницы программ уже ведут набор 2027. Их
  плату на 2027/28 искать, когда VIA выпустит новую таблицу.

## 3з. SEA и KP (2026-12-05)

- **SEA** (бывш. EASV, сайт `easv.dk` переехал на `s-e-a.dk`; `robots.txt`
  закрывает только `/wp/wp-admin/`). Плата — в PDF «Tuition fees 2024-2027»
  на странице для иностранцев. Набор на английском — две программы в
  Эсбьерге (раздел 3в). PDF скачан 2026-12-06 с согласия владельца
  ([Tuition-fees-2024-2027.pdf](https://www.easv.dk/app/uploads/2023/12/Tuition-fees-2024-2027.pdf),
  480 КБ, `pdftotext -raw`). Заголовок: «Tuition fees for 2024/2027».
  - AP degrees in Computer Science, Multimedia Design & Communication:
    1-й семестр с регистрацией — **7 500 €** (56 250 DKK); 2-й — **4 900 €**
    (36 750); 2-й год (3-й и 4-й семестры) — **8 000 €** (60 000); 5-й семестр
    Computer Science — **2 000 €** (15 000); повтор первого года — 8 000 €.
  - Итого (мой подсчёт): первый год — 12 400 €; Multimedia Design (4
    семестра) — 20 400 €; Computer Science (5 семестров) — 22 400 €.
  - Bachelor top-up (не в нашем списке — нет английской строки приёма):
    для своих выпускников 4 100 / 3 900 / 2 500 €, для остальных
    6 600 / 4 000 / 2 500 € за три семестра.
  - Не проверено: распространяется ли «2024/2027» на набор осени 2027 —
    перечитать в феврале вместе со ставками 2027/28 у остальных.
- **KP — английского набора нет.** Единственная «английская» программа
  каталога, Global Nutrition and Health (код 45012, строки 2026 нет),
  закрыта: последний набор — осень 2018 (легаси-страница KP). Датская
  Nutrition and Health ведётся только по-датски. **Плату собирать у 15
  учреждений, а не у 16** — KP выпадает по тому же правилу, что EK, UCL и
  Zealand (решение владельца: плата там, где английский набор подтверждён).
  IBA остаётся (программы вне общей подачи, раздел 3е).

**Рабочий список программ для сборщика** (56 программ, страницы, что
проверить в феврале) — `DK-ENGLISH-PROGRAMMES-2027.md`.

## 4. Что не проверено

- Сопоставление «учреждение → сайт» — моё, по названию; у восьми крупных
  проверено тем, что `robots.txt` ответил.
- Плата 2027/28 ещё не опубликована (найдены таблицы 2026/27).
- Страницы программ сами не открывал — это январская работа.
