# Норвегия, фаза 0: источник каталога

Начато 2026-12-02, по разделу 0 `docs/PLAN-NORDIC-2027.md` (Норвегия готова к
1 апреля, КТ-N0 — 20 декабря). Пометки: [прочитано] — я сам; [пересказ] —
инструмент; [поиск] — выдача; [robots] — файл прочитан мной.

**Коротко (обновлено 2026-12-02 после пробных запросов): источник есть —
открытые данные HK-dir (DBH) под NLOD, без ключа.** Таблица 370 даёт все
программы общей подачи 2026 года с числом мест и проходными по двум квотам,
таблица 347 — язык обучения, уровень, объём. Список программ Samordna opptak
закрыт для роботов, но он и не нужен. Раздел 2а.

## 1. Что закрыто

| Где | Что | Почему нельзя |
|---|---|---|
| `sok.samordnaopptak.no` | «Studieoversikten» — все программы общей подачи, с прошлогодними проходными | `Disallow: /` для всех [robots, 2026-12-02]. Я до проверки один раз открыл главную страницу (пустую оболочку приложения) — больше не обращаюсь |
| `utdanning.no` | Каталог и калькулятор | `robots.txt` открыт, задержка 5 с [robots], но инструменту сайт отвечает 403 — не обходим |

## 2. Открытые данные HK-dir (DBH), NLOD

- Интерфейс DBH: `https://dbh.hkdir.no/dbhapiklient/`, CSV или JSON; запросы
  `/hentJSONTabellData`, `/streamJsonData`, `/bulk-csv?rptNr=` [поиск: документация
  DBH от 03.12.2025]. Ключ (токен) — для учреждений и их закрытых данных; открытые
  таблицы, по описанию набора, без ключа [пересказ: data.norge.no].
- Лицензия — **NLOD 2.0** (норвежская лицензия открытых данных, требует указать
  источник) [пересказ: карточки DBH на data.norge.no].
- **Проверка 2026-12-12:** текст NLOD прочитать не удалось (страница лицензии на data.norge.no ответила 406). Выдача
  поиска из [документации DBH](https://dbh.hkdir.no/static/files/dokumenter/api/api_dokumentasjon.pdf) (PDF, не скачан)
  подтверждает: открытые данные — без входа, условия — NLOD, за последствия ошибок HK-dir не отвечает [поиск]. Как
  указывать источник — прочитать до выпуска. **Прочитано 2026-12-20** — `docs/PLAN-NORWAY.md`, «Лицензия NLOD».
- Набор **«Søknadsdata – kompetanse og poeng»** (таблица 379): поступающие, их
  приоритеты и баллы, общая подача и местные приёмы; **проходных и предложений
  мест в описании нет** [пересказ: data.norge.no, запись обновлена 18.05.2026].
- Таблица программ (студийные программы с языком и местом) — по описанию DBH
  есть («studieprogram» среди ключевых слов), номер не найден: страница
  документации таблиц — приложение на JavaScript [пересказ]. Список таблиц
  даёт «Tabell 1» в самом интерфейсе — это запрос.

## 2а. Пробные запросы к DBH (2026-12-02, с согласия владельца)

Четыре запроса к `https://dbh.hkdir.no/api/Tabeller/…`, без ключа; ответы —
во временной папке сессии, разбор — моим скриптом.

1. `hentJSONTabellData` для таблицы 1 — отказ 400 с подсказкой («groupBy должен
   содержать поле») — значит, интерфейс открыт и отвечает без ключа.
2. `bulk-csv?rptNr=1` — **перечень таблиц** (111 строк, 24 КБ). Нужные нам:

| № | Таблица | Что внутри (поля из перечня) |
|---|---|---|
| **370** | Studieplasser | вуз, программа (код и название), год, семестр, модель и тип приёма, **проходной в квоте первого аттестата и в обычной квоте**, **число мест** |
| **347** | Studieprogram | программа, уровень, объём, **язык обучения**, доля самофинансирования, годы предложения, код NUS |
| 379 | Søkertall og møtte | заявки по приоритетам, предложения, принятые, пришедшие — по программам |
| 571 | Gjennomsnittlige opptakspoeng | средние баллы поступающих |
| 132 | Søknader | заявки по программам |

3. `bulk-csv?rptNr=370` — **33 МБ**, 124 631 строка с 2007 года. За 2026 год:
   общая подача (`Opptakstype = N`) — **1368 строк, 1174 программы, 27 учреждений**
   (сходится с 1369 у HK-dir), осень; число мест — у всех 1368; проходной в
   квоте первого аттестата — у 471, в обычной — у 479 (у остальных 0: приняли
   всех подходящих — сходится с «66 % без проходного»). Ещё 6437 строк —
   местные приёмы вузов.
4. `bulk-csv?rptNr=347` — оборвано мной на 50 МБ (ограничение загрузки); в
   прочитанной части за 2026 год язык: норвежский 1058, северносаамский 178,
   **английский 114**.

Чего в DBH нет: описания программы, платы, ссылки на страницу и срока
подачи (срок у Samordna opptak общий — 15 апреля). Для полного прохода
таблицу 347 лучше брать запросом с фильтром по году, а не целиком.

**Вывод:** каталог, места и прошлогодние проходные Норвегии — из одного
открытого источника. Описание и ссылка — со страниц вузов (как в Дании) или
без них.

**Обновление 2026-12-20:** документация DBH (PDF, редакция от 26.05.2026) прочитана: источником называть DBH, данные не искажать.
Таблица 347 за один год берётся запросом `hentJSONTabellData` (14,7 МБ за 2026), таблица 370 — только целиком. Обе соединяются по коду вуза и
программы без потерь. Разбор — `docs/PLAN-NORWAY.md`, «Ход работ».

## 3. Проходные баллы

- Samordna opptak: «Poenggrenserapporten» — проходные основного и
  дополнительного приёма по каждой программе за 2026 год и прошлые годы
  [прочитано мной: страница «Poenggrenser», samordnaopptak.no, 2026-12-02].
  Отчёт — Tableau на `rapport-dv.educloud.no`; `robots.txt` у этого сервера нет
  (404). Интерактивный отчёт, выгрузки не видел.
- Проходной в «studieoversikten» — балл последнего принятого в
  **дополнительном** приёме (июль) [прочитано мной, там же].
- HK-dir публикует отчёт «Tilbudstall … Samordna opptak 2026» с проходными по
  всем программам; в 2026 году **1369 программ**, у 66,3 % проходного в квоте
  первого аттестата нет [поиск: hkdir.no].
- Частный проект `poenghjelpen` (GitHub) собирает проходные 2015–2026 со
  страниц Samordna opptak [поиск] — не источник для нас, но показывает, что
  данные есть в машиночитаемом виде где-то за отчётом.

## 4. Прочее

- **Сроки 2027** — пока не опубликованы: [страница сроков](https://www.samordnaopptak.no/universitet-og-hogskole/tidsfrister/)
  на 2026-12-06 озаглавлена «Gjeld for opptaket … i 2026» [прочитано]. Отдельного
  срока для иностранного аттестата ни она, ни раздел «Utdanning fra utlandet»
  не называют; 1 марта — только для Politihøgskolen, раннего приёма, særskilt
  vurdering и realkompetanse. Языковые требования для Балтии —
  `docs/checks/NORDIC-BALTIC-CERTIFICATE.md`. В 2026: 1 марта (ранний), **15 апреля** (основной),
  1 июля — смена приоритетов, 24 июля — ответ.
- **Правила баллов меняются** с 2027 и сильнее с 2028 — разобрано в разделе 4а.
- **Возраст цифрового согласия — 13 лет** (personopplysningsloven § 5);
  в 2025 году шло обсуждение повышения до 15 [поиск]. На 2026-12-03 принятого
  закона поиск не нашёл; `lovdata.no` закрыт для роботов — политику писать
  сразу с 15 (`docs/checks/NORDIC-CONSENT-AGE.md`).
- `utdanning.no` публикует как NLOD описания ~350 *направлений* (не программ
  вузов) [поиск: data.norge.no] — годится разве что для словаря.

## 4б. Английские бакалавриаты — подача прямо в вуз (прочитано 2026-12-09)

[страницы прочитаны через инструмент чтения; `robots.txt` у uio.no, ntnu.edu, samordnaopptak.no и studyinnorway.no эти страницы не закрывает]
- **Английских бакалавриатов мало**: ~350–369 английских программ в Норвегии, «most are on Masters level»
  ([Study in Norway](https://www.studyinnorway.no/study-opportunities)); у UiO — **один**
  ([UiO admission](https://www.uio.no/english/studies/admission/)): Technology Systems: Science and Engineering.
- **Пример UiO** ([admission, без норвежского](https://www.uio.no/english/studies/programmes/technology-systems/admission/admission-no-norwegian.html),
  изм. 13.11.2026): подача **через собственный портал вуза Søknadsweb**, не через Samordna opptak; портал открыт
  с 15 октября, **срок — 1 декабря**, начало — август; от норвежского «exempt»; нужен общий допуск (HEEQ/GSU),
  математика уровня R1 и ещё одна естественная наука; английский — оценка 4 в норвежской школе или тест.
  Год у срока не указан; рядом плата 2027/28 (218 000 NOK для граждан вне ЕС/ЕЭЗ), то есть, по всей видимости,
  это приём осени 2027 со сроком **1.12.2026 — уже прошёл** [вывод].
- **Плата**: граждане ЕС/ЕЭЗ в государственных вузах не платят
  ([Study in Norway, cost](https://www.studyinnorway.no/cost-and-requirements)); гражданину ЕС — регистрация в
  полиции в первые три месяца.
- **Samordna opptak** ([English](https://www.samordnaopptak.no/english/), [language requirements](https://www.samordnaopptak.no/english/language-requirements.html),
  изм. 20.01.2026) описывает только программы на норвежском: английские отправляет на studyinnorway.no. На той же
  странице: Bergenstesten прекращён в октябре 2022 (старые результаты указаны среди путей); TOEFL после 21.01.2026 —
  новая шкала «3,5» (непонятно, сверить).
- **NTNU**: на страницах приёма для ЕС/ЕЭЗ — только магистратура (ЕС/ЕЭЗ — 1 марта, вне ЕС — 1 декабря).
  UiB — страница приёма 404, не прочитано.
- ~~Для нас: срок часто 1 декабря, для приёма 2027 уже не успеваем~~ — **исправлено 2026-12-12**: вывод стоял
  на одном UiO. У UiA срок для ЕС — 1 марта, у частных вузов свои; но у NMBU без норвежского — тоже 1 декабря, см. ниже.

### Список и сроки для ЕС/ЕЭЗ (прочитано 2026-12-12)

[страницы прочитаны через инструмент чтения, дословные цитаты сверять при вводе данных; `robots.txt` проверен у
каждого сайта]

[Фильтр Bachelor на Study in Norway](https://www.studyinnorway.no/study-opportunities?f[0]=level:Bachelor) —
**34 программы**: Nord 7, Noroff 6, Agder (UiA) 5, BI 3, по 2 — Inland (INN), Kristiania, Fjellhaug, Norwegian School
of Leadership and Theology, Norges musikkhøgskole (NMH), по 1 — UiO, NMBU, Stavanger (UiS). Полнота списка не
проверена; сроков и платы в самом списке нет.

| Вуз, программа | Срок для ЕС/ЕЭЗ | Год на странице | Куда подавать |
|---|---|---|---|
| [UiA, Global Development Studies](https://www.uia.no/english/studies/programmes/global-development-studies-bachelor/index.html) | 1 февраля – **1 марта** | приём «Autumn 2027», у срока года нет | для ЕС не сказано |
| [INN, Animation / Game Art](https://www.inn.no/english/study-opportunities/our-studies/animation-and-digital-art/index.html) | **1 февраля – 15 апреля** (гражданство и образование ЕС/ЕЭЗ); вне ЕС — 1 декабря (решено 2026-12-13, ниже) | «год зачисления» | портал INN, вариант «English-taught programmes – Nordic/EU/EEA applicants» |
| [Nord, Biology](https://www.studyinnorway.no/study-opportunities/biology-bachelor-science) (только Study in Norway) | **15 апреля** | нет | не сказано |
| NMBU, International Environment and Development Studies | **расхождение**: [английская страница](https://www.nmbu.no/en/studies/bachelor/international-environment-and-development-studies) — 1 декабря, [норвежская](https://www.nmbu.no/studier/bachelor/internasjonale-miljo-og-utviklingsstudier) — 15 апреля | нет | **разобрано ниже**: без норвежского — 1 декабря, Søknadsweb |
| [UiS, Dance](https://www.studyinnorway.no/study-opportunities/dance) (только Study in Norway) | 15 декабря, видео до 15 января | нет, текст может быть про приём 2026 | не сказано |
| [NMH, классическое исполнительство](https://nmh.no/opptak/opptak-nmh) | **15 декабря 2026**, 23:59 | указан | Søknadsweb и анкета вуза; язык «NO/EN» |
| UiO, Technology Systems | 1 декабря | нет | Søknadsweb |

- Норвежский не нужен: прямо сказано у UiO, INN и UiS; у UiA, Nord и NMBU на английских страницах назван только английский.
- Плата: у Nord граждане ЕС/ЕЭЗ не платят (прямо); UiA и INN берут плату только с граждан других стран; у INN —
  семестровый сбор около 1000 NOK. Правило «ЕС бесплатно» относится к государственным; частные берут плату
  и с граждан ЕС — таблица ниже.
- **Закрыто**: `nord.no` запрещает ClaudeBot и anthropic-ai — не читать; страница UiS ответила 403 — не обходить.
- **Для нас**: единого срока и единого пути нет — оба поля хранить на программу, с годом. Без года на странице
  вуза срок не показывать как срок 2027 года.

### NMBU и INN: срок зависит от норвежского, а не от гражданства (прочитано 2026-12-12)

- **NMBU — расхождение разобрано.** Страница приёма ([международный путь](https://www.nmbu.no/en/studies/international-applicants-how-apply-bachelor-programme),
  [порядок подачи](https://www.nmbu.no/en/studies/application-procedures-study-programmes-taught-english)) делит абитуриентов так:
  - школа не в странах Севера **и** норвежский не подтверждён → **15 октября – 1 декабря**, через Søknadsweb;
    все документы об образовании и английском — тоже до 1 декабря, условного зачисления нет;
  - норвежский (B2) и английский подтверждены → 15 апреля, через Samordna opptak; норвежский здесь обязателен, хотя
    программа на английском.
  - Значит, для балтийского выпускника без норвежского срок — **1 декабря**. Года на странице нет; плата указана на
    2027/28, то есть приём осени 2027, по всей видимости, **уже закрыт** [вывод]. Гражданство на странице прямо не
    названо: то, что гражданин ЕС идёт этим же путём, следует из её условий и из английской страницы программы.
  - Выпускник текущего года к 1 декабря аттестата ещё не имеет: подать можно только после окончания школы, на
    следующий год [вывод из требования документов].
- **Английский у NMBU строже, чем у Samordna opptak** ([требования](https://www.nmbu.no/en/studies/language-requirements-programmes-taught-english-nmbu)):
  Латвия — государственный экзамен (с 2013) не ниже 70 % на уровне B2 или C1; Литва — английский B2 с оценкой от 4 или
  B1 со средней от 8,26; Эстония — 5,0 на выпускном школьном экзамене (с 2014) или госэкзамен от 58 %. Либо IELTS 6.0, TOEFL iBT 80.
  То есть языковое правило тоже хранить по вузу, а не одно на страну.
- **INN — решено 2026-12-13, см. раздел ниже; прежний разбор оставлен для истории.** На [странице](https://www.inn.no/english/study-opportunities/our-studies/animation-and-digital-art/index.html)
  две даты без пояснения: 1 декабря 2026 и 15 апреля 2027. Через Samordna opptak идут школы стран Севера и те, у кого есть
  норвежский; по образцу NMBU остальным, вероятно, 1 декабря, но страница этого не говорит. Спросить: opptak@inn.no.
- **UiA — подтверждено второй страницей** ([How to apply](https://www.uia.no/english/studies/how-to-apply/index.html)): ЕС/ЕЭЗ на
  английские программы — **1 февраля – 1 марта**; года нет, приём на странице программы — осень 2027. Портал для ЕС не назван.

### NHH — английский бакалавриат, которого нет в списке Study in Norway (прочитано 2026-12-13)

**Business, Economics and Data Science**, NHH (Берген), государственный вуз, начало в августе 2027.
[Порядок](https://nhh.no/en/study-programmes/application-and-admission/admission-bsc-in-business-economics-and-data-science/application-pathways-two-systems-one-destination/),
[требования по странам](https://www.nhh.no/en/study-programmes/application-and-admission/admission-bsc-in-business-economics-and-data-science/admission-requirements-bsc/),
[плата](https://www.nhh.no/en/study-programmes/application-and-admission/financial-matters/).

- **Граждане ЕС без норвежского: 1 января – 15 февраля 2027**, через Søknadsweb; документы — до той же даты. Год указан на странице.
  Вне ЕС — 1–15 ноября 2026, уже закрыт. С норвежским, шведским или датским — Samordna opptak, 1 февраля – 15 апреля 2027.
- **Выпускник этого года может подать** до аттестата: оценки за прошлые годы и прогноз — до 15 февраля, аттестат — до 6 июля 2027.
- Граждане ЕС за учёбу не платят; вне ЕС — 140 000 NOK за первый год.

| | Аттестат | Математика | Английский (или тест: IELTS, TOEFL и другие) |
|---|---|---|---|
| Латвия | общее или профессиональное среднее | математика в аттестате общего среднего **или** экзамен OMPT-F | государственный экзамен с 2013 года, от 70 % (B2 или C1) |
| Литва | brandos atestatas | **только** экзамен OMPT-F | B2 с оценкой от 4 или B1 со средней школьной от 8,26 |
| Эстония | аттестат гимназии или профшколы + три госэкзамена (с 2014 года можно два и языковой тест) | от 11 курсов **или** OMPT-F | B1 или B2 в аттестате от 5,0 или госэкзамен от 58 % |

Результат OMPT-F и теста по английскому нужен до 15 февраля, поэтому литовскому абитуриенту записываться надо уже в январе.

**Вывод о списке:** фильтр Study in Norway неполон — брать его отправной точкой, а вузы проверять по одному. Проверены ещё:
[UiT](https://en.uit.no/admission), [USN](https://www.usn.no/english/academics/how-to-apply/admission-contact-form/) и [HVL](https://www.hvl.no/en/studies-at-hvl/admission/) прямо
пишут, что английских бакалавриатов у них нет. Остальные семь — в следующем разделе. Частные — ниже.

### Остальные вузы по одному (прочитано 2026-12-13)

| Вуз | Английский бакалавриат | Что на странице |
|---|---|---|
| **KHiO** (Академия искусств, Осло) | **да, один: классический балет** | [языки](https://khio.no/en/study-information/apply-for-admission/language-requirements): «one English taught bachelor»; остальные требуют норвежский. Срок — [15 декабря 2026 – **15 февраля 2027**, 23:59](https://khio.no/en/study-information/apply-for-admission), свой Søknadsweb; в [карточке](https://khio.no/en/study-programmes/bakb) язык «Norwegian/English» |
| **Østfold** (актёрское дело, сценография) | **закрыты** | Учат на английском, на странице приёма даже стоит срок 1 марта, но вверху обеих программ — «This programme no longer admits students» ([актёры](https://www.hiof.no/english/studies/programmes/skuespill-bachelor-in-acting/), [сценография](https://www.hiof.no/english/studies/programmes/scenografi-bachelor-in-scenography/)). **Не показывать** |
| NTNU | нет | «NTNU offers no bachelor's degrees taught in English» ([ответы](https://www.ntnu.edu/studies/faq-undergraduate)); «Bachelor in English» требует норвежский |
| NLA | нет | на английском только две магистратуры ([список](https://www.nla.no/en/degree-seeking-students)) |
| UiB | нет | [раздел учёбы](https://www.uib.no/en/studies) предлагает на английском магистратуры; прямая фраза о бакалавриате — только из поиска (страница ответила 404) |
| OsloMet | не найдено | в [разделе приёма](https://www.oslomet.no/en/study/admission/) — только обмен и магистратура; прямой фразы нет |
| Molde | не найдено | [приём](https://www.himolde.no/english/studies/admission-degree-students/) на полную степень описан только для магистратур; бакалаврский уровень — обмен |
| VID | не читал | `robots.txt` запрещает ClaudeBot |

**Итог:** новых программ к списку Study in Norway — две: NHH и балет KHiO. **Урок Østfold для сборщика:** срок на странице приёма
не значит, что набор идёт, — сначала искать пометку «no longer admits» / «will not open» (такая же у Kristiania).

### INN, NMBU, UiA: уточнения (прочитано 2026-12-13)

- **INN** — [порядок подачи](https://www.inn.no/english/study-options/incoming-full-degree-students/application-guidelines/): портал открыт для ЕС с 1 февраля, срок подачи и документов — **15 апреля**, ответ — до
  конца мая. «Citizenship **and** education from EU/EEA»: гражданину ЕС с аттестатом третьей страны — 1 декабря. [Study in Norway](https://www.studyinnorway.no/study-opportunities/bachelor-animation-and-digital-art) пишет то же;
  норвежский не нужен, есть вступительная работа.
- **NMBU** — подтверждено прямо: «International applicants (including EU/EEA): 1 December»
  ([страница программы](https://www.nmbu.no/en/studies/bachelor/international-environment-and-development-studies)). Прежний вывод больше не вывод, а текст вуза.
- **UiA, English (Bachelor)** — [страница](https://www.uia.no/english/studies/programmes/english-bachelor/index.html): ЕС/ЕЭЗ — 1 февраля – 1 марта; граждане стран Севера и живущие в Норвегии — до 15 апреля.

**Порядок сроков для балтийского абитуриента:** NMBU и UiO 1 декабря (прошли) → NHH и балет KHiO **15 февраля** → UiA и BI **1 марта** → INN, Nord,
Kristiania **15 апреля**. Норвегию мы открываем 1 апреля — к этому дню пройдут сроки NHH, KHiO, UiA и BI.

### Частные вузы: плата есть и для граждан ЕС (прочитано 2026-12-12)

[страницы прочитаны через инструмент чтения, цитаты сверять при вводе; `robots.txt` этих сайтов страницы не закрывает]

| Вуз и программы на английском | Плата для ЕС/ЕЭЗ | Вне ЕС | Срок для ЕС/ЕЭЗ | Куда подавать |
|---|---|---|---|---|
| **BI**: Business Administration, Data Science for Business, Digital Business | [110 700 NOK в год, 2027/28](https://www.bi.no/en/programmes-and-individual-courses/admissions/tuition-fees/tuition-fee-bachelor-of-business-administration/) | 144 000 | приоритетный — **1 марта** для «international applicants»; потом приём, пока есть места (года нет) | портал BI, не Samordna |
| **Kristiania**: Computer Arts | [128 600 NOK в год, 2027/28](https://www.kristiania.no/en/study-at-kristiania/price-overview/) | 205 800 | [**15 апреля**](https://www.kristiania.no/en/studies/bachelors-degree/computer-arts/), аттестат до 1 июля (года нет, приём — Fall 2027) | портал Mitt Kristiania |
| **Noroff**: 6 программ, **все онлайн** | [50 000 NOK за семестр](https://www.noroff.no/en/studies/university-college/cyber-security), начало 9.08.2027 | отдельная цена не названа | [срока для ЕС нет](https://www.noroff.no/en/admission), советуют за месяц до начала | портал Noroff |
| **HLT** (Leadership and Theology): 2 программы | [9 900 NOK за семестр + 690 сбор, **осень 2026**](https://hlt.no/en/semester-fee/) | 59 000 в первый год | [на странице приёма](https://hlt.no/en/admissions/) даты противоречат друг другу (15 декабря 2026 — на весну 2027, «March», 15 апреля) — **не показывать** | портал вуза |
| **Fjellhaug**: 2 программы | не прочитано: сайт обрывает соединение | — | — | — |

- BI: английский — IELTS 6.0, TOEFL iBT 80 и другие тесты не старше двух лет; норвежский среди требований не назван
  ([требования](https://www.bi.no/en/programmes-and-individual-courses/admissions/admission-requirements/bachelor-programmes/), обновлено 13.11.2026).
  Прямой фразы «срок для ЕС» у BI нет: «international» — 1 марта, «outside EU/EEA» — 1 июня, «Norwegian» — 15 апреля.
- Математика уровня R1 или S1+S2 нужна на BI Data Science и у Noroff на трёх программах (Applied Data Science, Cyber
  Security, Digital Forensics).
- Kristiania: бакалавриаты [Artificial Intelligence](https://www.kristiania.no/en/studies/bachelors-degree/artificial-intelligence/) и [Data Science](https://www.kristiania.no/en/studies/bachelors-degree/data-science/) «will not open for
  applications for the academic year 2026/2027», а в [списке английских](https://www.kristiania.no/en/studies/bachelors-degree/) остался один Computer Arts — **не показывать** (прочитано 2026-12-13); в
  январе открыть ещё раз.
- Noroff — 6 из 34 программ списка, и все дистанционные: переезд в Норвегию не нужен. В каталоге такая программа обязана
  быть помечена как онлайн.
- **Для нас:** у норвежской программы нужны поля «тип вуза / плата для ЕС», «срок» с условием («без норвежского» / «с
  норвежским»), «куда подавать» и «онлайн». Фраза «в Норвегии для ЕС бесплатно» без оговорки о частных вузах неверна.

## 4а. Расчёт балла для норвежских выпускников (прочитано 2026-12-06)

Источник — страницы Samordna opptak (`robots.txt` разрешает; закрыты только
`/vrtx`, `/info-arkiv/`, `/info2`). Норма — opptaksforskrifta на `lovdata.no`,
но этот сайт закрыт для роботов в `robots.txt`, поэтому текст нормы не читан.
Правила ниже — для приёма **2026/27**; что меняется в 2027 и 2028 — в конце.

**Формула** ([Poengberegning](https://www.samordnaopptak.no/universitet-og-hogskole/poengberegning/);
[Ordinær kvote](https://www.samordnaopptak.no/universitet-og-hogskole/opptakskvoter/ordiner-kvote.html), изм. 2026-01-30):
- skolepoeng = karakterpoeng + realfagspoeng + språkpoeng + kjønnspoeng +
  баллы вступительного испытания;
- konkurransepoeng = skolepoeng + alderspoeng + tilleggspoeng.

**Karakterpoeng** — средняя оценка аттестата × 10; средняя 4,5 даёт 45
([Karakterpoeng](https://www.samordnaopptak.no/universitet-og-hogskole/poengberegning/karakterpoeng/), дата на странице не указана).
Правило округления на странице не названо.

**Realfagspoeng и språkpoeng — вместе не больше 4**
([Realfagspoeng](https://www.samordnaopptak.no/universitet-og-hogskole/poengberegning/realfagspoeng.html),
[Språkpoeng](https://www.samordnaopptak.no/universitet-og-hogskole/poengberegning/sprakpoeng.html), обе изм. 2026-03-23):
- естественные науки: Matematikk R2 и Fysikk 2 — по 1, большинство других
  курсов в списке — по 0,5; за одинаковые или пересекающиеся предметы не больше 1,5;
- иностранный язык уровня III как programfag — 1,0, уровни I и II — по 0,5; за
  один язык не больше 1,5; за английский, скандинавские языки и язык как
  fellesfag баллов нет.

**Kjønnspoeng** — баллы за пол на перечисленных программах 2026/27
([Kjønnspoeng](https://www.samordnaopptak.no/universitet-og-hogskole/poengberegning/kjonnspoeng.html), изм. 2026-03-23): мужчинам
2 балла (например, сестринское дело в UiA и LDH, ветеринария NMBU, bioingeniør UiT
и NTNU) или 1 балл (психология-профессия NTNU, UiB, UiO, UiT); женщинам 2 балла на
ряде инженерных программ NTNU. Список — на странице, у калькулятора он нужен
таблицей «программа → пол → баллы».

**Вступительные испытания** ([Poeng for opptaksprøver](https://www.samordnaopptak.no/universitet-og-hogskole/poengberegning/poeng-for-opptaksprover.html),
изм. 2026-02-02): на части программ баллы испытания прибавляются, на части отбор
только по испытанию (сколько баллов и какой максимум — на странице нет).

**Alderspoeng** ([Alderspoeng](https://www.samordnaopptak.no/universitet-og-hogskole/poengberegning/alderspoeng.html), изм. 2026-03-23):
2 балла за каждый год с года, когда исполняется 20, не больше 8. Для старта осенью
2026 / весной 2027: 2006 г. р. — 2, 2005 — 4, 2004 — 6, 2003 и раньше — 8.

**Tilleggspoeng** ([Tilleggspoeng](https://www.samordnaopptak.no/universitet-og-hogskole/poengberegning/tilleggspoeng.html), изм. 2026-03-23):
в обычной квоте до 2 баллов за народную высшую школу, военную или гражданскую
службу, fagskole или высшее образование, всего не больше 2.

**Квоты** ([Kvote for førstegangsvitnemål](https://www.samordnaopptak.no/universitet-og-hogskole/opptakskvoter/kvote-for-forstegangsvitnemal.html),
изм. 2026-04-17): **50 %** мест — в квоте первого аттестата (кому в год подачи
исполняется не больше 21 года), конкурс по skolepoeng без alderspoeng и
tilleggspoeng. В обычной квоте конкурируют все, по konkurransepoeng; её долю
страница не называет (вывод «вторая половина» — мой).

**Изменения** ([Nye regler for opptak](https://www.samordnaopptak.no/universitet-og-hogskole/aktuelt/nye-regler-for-opptak-til-hoyere-utdanning.html),
изм. 2026-11-02; KD и текст новой forskrift не читаны):
- **приём 2027:** правило 23/5 становится 23/6; «særskilt vurdering» отменяется;
  при равных баллах — жребий, а не возраст; вузы могут ранжировать по своим
  испытаниям без разрешения KD и просить квоты по полу;
- **приём 2028:** нет alderspoeng и kjønnspoeng; språkpoeng и часть realfagspoeng
  меняются; tilleggspoeng за службу 1 вместо 2, за народную школу, fagskole и
  вуз — нет; квота первого аттестата — до 23 лет и 65 % мест; двойного
  ранжирования нет; новый балл за саамский как первый язык.

**Для калькулятора** (вывод): на 2027 год формула выше без изменений в баллах —
нужны оценки, предметы для realfag/språk, год рождения, служба/народная школа и
программа (kjønnspoeng, испытание). В 2028 году формула меняется — калькулятор
писать так, чтобы правила года были данными (как правило 2 проекта). Рядом с
баллом — проходной прошлого года по квоте как факт (раздел 3, решение 2026-11-30).

## 5. Что предлагаю дальше

1. ~~Пробные запросы к DBH~~ — сделано 2026-12-02 (раздел 2а): каталог и
   проходные — таблицы 370 и 347.
2. **Письмо в HK-dir / Samordna opptak** (теперь необязательно: NLOD уже разрешает показ со ссылкой) (`dbh@hkdir.no` — адрес из поиска):
   есть ли открытая выгрузка списка программ общей подачи и проходных
   («Poenggrenserapporten») и можно ли их показывать со ссылкой.
3. ~~Перенос к 2028~~ — не нужен: источник найден.

Скачано: одна страница `samordnaopptak.no` (HTML) и четыре ответа DBH (~83 МБ, из них 50 МБ — оборванная таблица 347) — во временной папке сессии.
