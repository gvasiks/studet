# Переписка с приёмными комиссиями

План 2026-09-21, неделя 2, пункт 04. Разбор формул автоматикой (правило 5/6
CLAUDE.md: «автоматика ничего не додумывает») упёрся в места, где документ
приёма не говорит, как считать. Единственный способ сдвинуться — спросить
сам вуз. Отправка — ваше действие, не моё (правило проекта: сообщения от
вашего имени я не отправляю). Здесь: регламент учёта переписки и шесть
черновиков писем, готовых к отправке или правке.

**Почему сейчас.** Приёмная кампания 2026 года кончилась, к правилам 2027/28
(публикация обязательна до 30 ноября) вузы ещё не приступили — сентябрь
единственное спокойное окно перед декабрьской сверкой.

## Регламент учёта

Одно письмо на вуз, не на вопрос — три-четыре вопроса списком, с точной
цитатой непонятного пункта и коротким объяснением, кто мы. Таблица ниже —
единственный источник состояния переписки; заполняете при отправке и при
получении ответа.

| Вуз | Отправлено | Кому | Ответ получен | Что ответили | Ссылка на файл ответа |
|---|---|---|---|---|---|
| ЛУ | — | — | — | — | — |
| RSU | — | — | — | — | — |
| РТУ | — | — | — | — | — |
| LBTU | — | — | — | — | — |
| DU | — | — | — | — | — |
| Ventspils | — | — | — | — | — |
| RNU (язык обучения, правила 2027/28) | — | — | — | — | — |
| BSA (правила 2027/28) | — | — | — | — | — |
| BVK (правила 2027/28) | — | — | — | — | — |
| RBK (правила 2027/28) | — | — | — | — | — |
| TSI (язык обучения) | — | — | — | — | — |
| Turība (как отбирают местных) | — | — | — | — | — |
| RAI, TSI, LMA, EKA, LKA, DMK, RTK, UCAK, LJK, RSU SKMK, SSE Riga, RGSL, LNAA, LU RMK (отбор и ЦЭ) | — | — | — | — | — |

**Ответ вуза приравнивается к источнику фактов** (правило 5 CLAUDE.md) наравне
с утверждённым PDF: сохраните его текст (письмо целиком, со всеми
формальностями, не выжимку) рядом с документом-источником этого вуза —
`docs/source-documents/<вуз>/otbilde-YYYY-MM-DD.txt` (или скриншот/PDF письма,
если ответ пришёл не текстом) — и впишите путь в столбец «Ссылка» здесь.
Дальше я перенесу разбор формулы с новым правилом в `pipeline/src/formulas_*.py`.

**Если ответа нет к декабрьскому циклу сверки** — соответствующие программы
остаются неразобранными, страница честно говорит «формула не разобрана»,
подтверждать нечего.

## Шаблон

```
Kam: <адрес приёмной комиссии>
Tēma: Jautājumi par konkursa vērtējuma aprēķināšanu <programma/studiju virziens>

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās (studiju programmu katalogs, konkursa punktu
kalkulators). Strādājam pēc <Jūsu Uzņemšanas noteikumu> teksta, taču
<X> punktā mums nav skaidrs, kā aprēķina rezultātu šādā gadījumā:

<jautājumi>

Būsim pateicīgi par precizējumu — tas ļaus mums pareizi parādīt
konkursa vērtējuma aprēķinu Jūsu programmām.

Ar cieņu,
<vārds, uzvārds>
<kontakti>
```

## Черновики по вузам

### ЛУ

**Адрес:** `uznemsana@lu.lv` — указан на странице
[lu.lv/gribustudet/uznemsanas-kartiba/pamatstudijas](https://www.lu.lv/gribustudet/uznemsanas-kartiba/pamatstudijas/)
(проверено 2026-10-25; там же `studijas@lu.lv` для общих вопросов).

**Источник (с 2026-12-05 — 2027/28):** «Uzņemšanas prasības un kritēriji pamatstudiju programmās
2027./2028. akadēmiskajā gadā» (LU 30.11.2026. rīkojums Nr. 1-4/411, `docs/source-documents/lu/uzn-prasibas-pamat-2027-28.pdf`).
Все три вопроса сверены с текстом 2027/28 — там так же не решены; «Fizika» теперь п. 2.2.3 (было 2.2.4).

```
Kam: uznemsana@lu.lv
Tēma: Jautājumi par konkursa vērtējuma aprēķināšanu vairākās bakalaura programmās

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Strādājam pēc LU uzņemšanas prasību un kritēriju
2027./2028. akadēmiskajam gadam teksta (rīkojums Nr. 1-4/411), taču vairākos
punktos mums nav skaidrs, kā aprēķina konkursa vērtējumu:

1. Programmās, kur formulā ir "CE fizikā vai CE ķīmijā, vai CE bioloģijā"
   (piemēram, 2.7.2. "Ārstniecība"), — ja reflektants kārtojis vairākus no
   šiem eksāmeniem, konkursa vērtējumā ņem vērā tikai vienu (labāko?) vai
   summē visus?

2. Programmās "Fizika" (2.2.3.) un "Ķīmija" (2.7.8.) doti divi varianti
   ("1.a" un "1.b") ar atšķirīgiem svariem vienam un tam pašam CE komplektam.
   Pēc kāda kritērija nosaka, kurš variants attiecas uz konkrētu reflektantu?

3. Programmā "Filoloģija" (2.3.3.) un dažās citās ar apakšprogrammām katrai
   apakšprogrammai norādīta sava formula ar atšķirīgiem svariem. Vai
   apakšprogrammas uzskatāmas par atsevišķām konkursa vienībām reģistrācijā,
   vai reflektants konkurē vienā kopīgā sarakstā pēc kādas vienotas formulas?

Būsim pateicīgi par precizējumu.

Ar cieņu,
<vārds, uzvārds>
```

### RSU

**Адрес:** `uk@rsu.lv` (Uzņemšanas komisija — указан в документе правил).

**Источник (с 2026-12-05 — 2027/28):** «Uzņemšanas noteikumi īsā cikla, pirmā cikla un otrā cikla
studiju programmās 2027./2028. akadēmiskajam gadam» (RSU 13.11.2026. Nr. 1-PB-9/85/2026,
`docs/source-documents/rsu/uznemsanas-noteikumi-pamatstudijas-2027-28.pdf`).
«CE ķīmijā vai bioloģijā» уже считается как «лучший из двух» — решение владельца 2026-11-30, не ответ вуза;
ответ RSU его подтвердит или поправит. «Gala atzīme bioloģijā vai dabaszinībās» в 2027/28 осталась и не разобрана.

```
Kam: uk@rsu.lv
Tēma: Jautājums par konkursa vērtēšanas kritērijiem vairākās programmās

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Strādājam pēc RSU uzņemšanas noteikumu 2027./2028.
akadēmiskajam gadam teksta (Nr. 1-PB-9/85/2026), taču
vairāku programmu (piemēram, Audiologopēdija, Ergoterapija, Māszinības,
Farmācija, Medicīna, Uzturs) konkursa vērtēšanas kritērijos ir formulējums
"gala atzīme bioloģijā vai dabaszinībās" vai "CE ķīmijā vai bioloģijā".

Ja reflektantam vidējās izglītības dokumentā ir gan atzīme bioloģijā, gan
dabaszinībās (vai kārtoti abi CE — ķīmijā un bioloģijā) — konkursa vērtējumā
ņem vērā labāko no tiem, vai kādu citu kārtību?

Būsim pateicīgi par precizējumu.

Ar cieņu,
<vārds, uzvārds>
```

### РТУ

**Адрес:** отдельного адреса приёмной комиссии на сайте РТУ нет (проверено
2026-10-25: страницы «Uzņemšana», «Kontakti» и вопросов-ответов; для вопросов
поступающих сайт предлагает чат). Остаётся общий `info@rtu.lv` с просьбой
передать письмо приёмной комиссии — или чат на
[rtu.lv/lv/tools/chat_page](https://www.rtu.lv/lv/tools/chat_page).

**Источник:** «Uzņemšanas noteikumi īsā cikla un pirmā cikla studiju
programmās 2026./2027. akadēmiskajā gadā», 31.1. punkts (RTU Senāta
24.11.2025. protokollēmums Nr. 697, `docs/source-documents/rtu/uznemsanas-noteikumi-pamatstudijas-2026-27.html`).

**2026-12-12:** правила РТУ на 2027/28 вышли (Senāts 23.11.2026, protokollēmums Nr. 707). Письмо пока не
отправлять. По первому просмотру: вопрос 2 снят — раздел 31 теперь называет программы поимённо под каждой
формулой; вопрос 1 остаётся — «fizikā un/vai ķīmijā reizina ar koeficientu 1,00» стоит без пояснения. После разбора
правил переписать письмо: год, пункт, без вопроса 2.

Четыре вопроса: первый — по формуле, остальные — по данным каталога; можно
отправить одним письмом или двумя, если у РТУ разные адреса для методических
и технических вопросов.

Вопросы 3 и 4 добавлены 2026-10-10. При сборе каталога выяснилось, что два
официальных реестра РТУ расходятся: на латышской карточке язык у 78 программ
из 150 стоит «Latviešu, Angļu», а в английском реестре для поступающих
программ всего 55. Сейчас каталог берёт латышские программы из латышского
реестра, английские — из английского (`pipeline/src/rtu_languages.py`), и
несколько программ стоят в нём дважды. Цены и названия в вопросе 4 сверены с
обоими реестрами 2026-10-10 — перед отправкой проверьте, что они не изменились.

```
Kam: info@rtu.lv (lūgums pārsūtīt Uzņemšanas komisijai)
Tēma: Jautājumi par konkursa vērtējuma aprēķinu, studiju virzieniem un studiju valodu

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Strādājam pēc RTU uzņemšanas noteikumu 2026./2027.
akadēmiskajam gadam teksta, 31.1. punkta, taču mums nav skaidrs:

1. Formulā "CE procentu kopvērtējumu fizikā un/vai ķīmijā reizina ar
   koeficientu 1,00" (31.1. punkts) — ja reflektants kārtojis abus CE
   (fizikā un ķīmijā), vērtējumā ņem vērā labāko no tiem, vai abus summē?

2. Vai ir publiski pieejams saraksts, kas katru pamatstudiju programmu
   piesaista kādam no 31.1.–31.9. punktā minētajiem studiju virzieniem
   (piemēram, "Informācijas tehnoloģija, datortehnika, elektronika,
   telekomunikācijas, datorvadība un datorzinātne")? Reģistrā
   (rtu.lv/lv/studijas/visas-studiju-programmas) šī piesaiste nav norādīta.

3. Programmas kartītē laukā "Īstenošanas valoda" daudzām programmām norādīts
   "Latviešu, Angļu" — piemēram, bakalaura programmai "Ķīmija un ķīmijas
   tehnoloģija" (KBM). Taču angļu valodas reģistrā
   (rtu.lv/en/studies/all-study-programmes) šādas bakalaura programmas nav.
   Vai "Angļu" šajā laukā nozīmē, ka programmā šobrīd notiek uzņemšana
   studijām angļu valodā, vai tikai to, ka programmu ir atļauts īstenot arī
   angļu valodā? Vai par uzņemšanu studijām angļu valodā var paļauties uz
   angļu valodas reģistru?

4. Vai latviešu reģistra programma "Būvniecība (angļu valodā)" (BBB, maksa
   gadā € 3 500) un angļu reģistra programma "Civil Engineering" (bakalaura
   studijas, € 4 030 gadā ES valstu pilsoņiem) ir viena un tā pati programma?
   Tāds pats jautājums par "Finanšu pārvaldības informācijas sistēmas" (DCP,
   € 3 480) un "Finance management information systems" (€ 3 500). Ja
   programmas ir vienas un tās pašas — no kā atkarīga maksas atšķirība?

Būsim pateicīgi par precizējumu.

Ar cieņu,
<vārds, uzvārds>
```

### LBTU

**Адрес:** `edokuments@lbtu.lv` (адрес приёма документов из шапки правил;
если для методических вопросов есть отдельный адрес приёмной комиссии,
замените).

**Источник (с 2026-12-05 — 2027/28):** «Uzņemšanas noteikumi pamatstudijās 2027./2028. studiju gadam»
(LBTU Senāta 11.11.2026. lēmums Nr. 12-112,
`docs/source-documents/lbtu/uznemsanas-noteikumi-pamatstudijas-2027-28-stg-11112026.pdf`). Фраза про
коэффициент 1,25 в 2027/28 дословно та же. Формула извлекается текстом в режиме `layout` (стр. 6): цитата второго
вопроса сверена 2026-12-05 и поправлена — в 2027/28 у аттестата множитель «8 × GA» (в черновике стояло «10 × GA»).
Третий вопрос (программа «Lauksaimniecības inženierzinātne» пропала из правил) добавлен 2026-12-05 по решению владельца.

```
Kam: edokuments@lbtu.lv
Tēma: Jautājumi par konkursa balles aprēķina formulu

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Strādājam pēc LBTU uzņemšanas noteikumu pamatstudijās
2027./2028. studiju gadam teksta (lēmums Nr. 12-112), taču trīs jautājumi mums
nav skaidri:

1. Punktā par konkursa balles aprēķina formulu teikts: "Ja centralizētie
   eksāmeni ir kārtoti augstākajā mācību satura apguves līmenī, papildus
   tiek pielietots koeficients 1,25." Uz kuru formulas daļu šis koeficients
   attiecas — uz visu iegūto balli summā, vai tikai uz to CE, kas kārtots
   augstākajā līmenī?

2. Formulā ir loceklis "2 × (CE līmeņa koeficients × CE fakultātes
   obligāti noteiktajā mācību priekšmetā vai 8 × GA obligāti noteiktajā
   mācību priekšmetā)". Ja
   reflektantam ir gan attiecīgā CE rezultāts, gan gada atzīme šajā
   priekšmetā, — vērtējumā izmanto CE, vai to, kas dod augstāku rezultātu?

3. 2026./2027. studiju gada noteikumos bija akadēmiskā bakalaura programma
   "Lauksaimniecības inženierzinātne", bet 2027./2028. studiju gada
   noteikumos tās vairs nav — ne prasību tabulā, ne programmu sarakstā.
   Vai 2027. gadā uzņemšana šajā programmā nenotiks?

Būsim pateicīgi par precizējumu.

Ar cieņu,
<vārds, uzvārds>
```

### DU

**Адрес:** `uznemsana@du.lv` — указан на странице
[du.lv/gribu-studet/uznemsana](https://du.lv/gribu-studet/uznemsana/)
(проверено 2026-10-25; телефон приёмной комиссии 65421198 — запасной канал).

**Источник (с 2026-12-05 — правила 2027 года):** «Uzņemšanas noteikumi pilna un
nepilna laika pamatstudijām 2027. gadā» (DU Senāta 30.11.2026, protokols Nr. 14,
`docs/source-documents/du/uznemsanas-noteikumi-pamatstudijas-2027.pdf`) и «Studiju
iespējas» 2027 (коэффициенты по программам,
`docs/source-documents/du/studiju-iespejas-pamatstudijas-2027.pdf`). Оба вопроса
проверены по тексту 2027 года: в документе 2027 года они так же не решены, как и в
2026-м. Ответ открывает формулы DU (правило 4.3: «papildus noteiktajā mācību
priekšmetā CE … /eksāmena atzīme vidējās izglītības dokumentā × koeficients»).

```
Kam: uznemsana@du.lv
Tēma: Jautājums par konkursa punktu aprēķinu (papildu punkti)

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Strādājam pēc DU "Uzņemšanas noteikumi pilna un
nepilna laika pamatstudijām 2027. gadā" (4.3. punkts) un "Studiju iespējas"
2027. gadam teksta, un vēlamies precizēt divas lietas par papildu punktiem.

1. Vairākās programmās (piemēram, Informācijas tehnoloģijas, Māszinības)
   papildu punktu ailē ir norādīts gan CE priekšmetā, gan "eksāmens/ieskaite
   atestātā" tajā pašā vai radniecīgā priekšmetā. Ja reflektantam ir gan CE
   rezultāts, gan atzīme atestātā, — konkursa punktu summā izmanto CE,
   atestāta atzīmi vai labāko no tiem?

2. Ja papildu punktu ailē ir vairāki priekšmeti ar koeficientu (piemēram,
   Bioloģija un Ķīmija: CE bioloģijā 0,59 un CE ķīmijā 0,59), un reflektants
   ir kārtojis abus, — summā tiek ieskaitīti abi priekšmeti vai tikai viens
   (labākais)?

Būsim pateicīgi par precizējumu.

Ar cieņu,
<vārds, uzvārds>
```

### Ventspils Augstskola

**Адрес:** `studijas@venta.lv`.

**Источник (с 2026-12-05 — 2027/28):** «Uzņemšanas noteikumi un imatrikulācijas kārtība Ventspils
Augstskolā 2027./2028. akadēmiskajā gadā» (VeA Senāta 30.11.2026. lēmums Nr. 26-45,
`docs/source-documents/venta/uznemsanas-noteikumi-2027-28.pdf`). Формула «Elektronikas inženierija» с «P4 – CE
fizikā (ja ir kārtots)» × 0,1 в 2027/28 та же.

```
Kam: studijas@venta.lv
Tēma: Jautājums par konkursa rezultāta aprēķinu programmā "Elektronikas inženierija"

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Strādājam pēc VeA uzņemšanas noteikumu 2027./2028.
akadēmiskajam gadam teksta (lēmums Nr. 26-45), taču programmā "Elektronikas inženierija" mums nav skaidrs
formulas pēdējais loceklis.

Pārējiem locekļiem summa dod tieši 100 punktus (P1×0,6 + P2×0,2 + P3×0,1 +
0,1×vidējā vērtība). Papildus tam formulā ir "P4 – CE fizikā (ja ir
kārtots)" ar koeficientu 0,1, kas — ja fizika kārtota — paaugstina
maksimāli iespējamo rezultātu līdz 110 punktiem 100 punktu skalā.

Vai P4 tiešām summējas virs pārējiem locekļiem (t.i., fizikas CE dod
papildu punktus bez maksimuma), vai tas kādā gadījumā aizstāj kādu no
pārējiem locekļiem?

Būsim pateicīgi par precizējumu.

Ar cieņu,
<vārds, uzvārds>
```

### RNU — язык обучения и срок публикации правил

Не про формулу, а про каталог. Добавлено 2026-10-10 после сверки с NIID
(`docs/checks/NIID-LANGUAGE-REVIEW.md`).

**Адрес:** отдельного адреса приёмной комиссии на сайте нет (проверено
2026-10-25, главная и «Uzņemšana»); общий — `rnu@rnu.lv`.

**Зачем.** На английских страницах шести программ RNU язык обучения не указан;
в NIID у всех шести стоит «latviešu/angļu (LV/EN)». По решению владельца каждая
записана в каталог двумя записями, латышской и английской, — с оговоркой, что
два языка в реестре значат «разрешено вести», а не «идёт набор». Ответ вуза
эту оговорку снимает: поток, на который не набирают, убирается одной строкой
в `pipeline/src/niid_languages.py`.

```
Kam: rnu@rnu.lv
Tēma: Jautājumi par studiju valodu un uzņemšanas noteikumiem 2027./2028. gadam

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Jūsu mājaslapas angļu valodas sadaļā šādām programmām
studiju valoda nav norādīta, savukārt NIID.lv tām norādīts "latviešu/angļu
(LV/EN)":

- Informācijas sistēmas (bakalaura studijas);
- Uzņēmējdarbības vadība (bakalaura studijas);
- Uzņēmējdarbības vadība tūrismā (bakalaura studijas);
- Tūrisma pakalpojumu organizēšana (īsā cikla studijas);
- Uzņēmējdarbības vadība (maģistra studijas);
- Datorsistēmas (maģistra studijas).

1. Vai 2027./2028. akadēmiskajā gadā katrā no šīm programmām notiek uzņemšana
   gan studijām latviešu valodā, gan studijām angļu valodā?

2. Ja kādā programmā uzņemšana notiek tikai vienā valodā — kurā?

3. Jūsu mājaslapā šobrīd pieejami uzņemšanas noteikumi 2026./2027. akadēmiskajam
   gadam. Kad plānojat publicēt noteikumus 2027./2028. akadēmiskajam gadam, un
   no kura datuma varēs reģistrēties studijām?

Būsim pateicīgi par precizējumu — tas ļaus mums pareizi parādīt studiju
valodu Jūsu programmām.

Ar cieņu,
<vārds, uzvārds>
```

### TSI — язык обучения

Тот же вопрос, три программы. Добавлено 2026-10-10.

**Адрес:** уточнить на [tsi.lv](https://tsi.lv) — приёмная комиссия. Сайт
закрыт для ИИ-агентов в `robots.txt`, я его не читал — адрес нужно найти вручную.

**Зачем.** У трёх программ TSI блок языка на странице пустой; в NIID у всех
трёх «latviešu/angļu (LV/EN)». В каталоге каждая записана двумя записями;
английская была и раньше, латышская добавлена по NIID.

```
Kam: <adrese>
Tēma: Jautājums par studiju valodu trīs studiju programmās

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Jūsu mājaslapā šādām programmām studiju valoda nav
norādīta, savukārt NIID.lv tām norādīts "latviešu/angļu (LV/EN)":

- Intelektisks transports un viedā loģistika (maģistra studijas);
- Telemātika un loģistika (doktora studijas);
- Digitālā ekonomika un uzņēmējdarbība (doktora studijas).

1. Vai 2027./2028. akadēmiskajā gadā šajās programmās notiek uzņemšana arī
   studijām latviešu valodā, vai tikai angļu valodā?

Būsim pateicīgi par precizējumu.

Ar cieņu,
<vārds, uzvārds>
```

### Turība — как отбирают местных выпускников

Добавлено 2026-10-22.

**Адрес:** уточнить на [turiba.lv](https://www.turiba.lv/lv/uznemsana) — Uzņemšanas komisija.

**Зачем.** Тип отбора Turība записан черновиком «вступительные испытания»
(`seed_admission_types.py`) по английской странице
`turiba.lv/en/admission/admission` — она для иностранцев (тесты, собеседование,
проверка документов в AIC). Латышская страница `turiba.lv/lv/uznemsana`
(прочитана 2026-10-22) для местных требует сертификаты ЦЭ по латышскому,
математике и иностранному языку и упоминает только тест по языку для
распределения по группам — ни вступительных испытаний, ни конкурса. Пока ответа
нет, тип не подтверждается: на карточке без подтверждённого типа просто нет
фразы о способе отбора. Turība открывает приём 5 января — вопрос до декабря.

**Важно:** `robots.txt` turiba.lv закрывает сайт для ИИ-агентов (`anthropic-ai`,
`ClaudeBot`); страницу 2026-10-22 я прочитал, не проверив это, — ошибка, больше
сайт не читаю. Пересказ выше перепроверьте сами в браузере перед отправкой.

```
Kam: <adrese>
Tēma: Jautājums par uzņemšanas kārtību pamatstudiju programmās

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Jūsu mājaslapā (sadaļā "Uzņemšana") norādīts, ka
reflektantiem jāiesniedz centralizēto eksāmenu sertifikāti latviešu valodā,
matemātikā un svešvalodā, taču nav minēts, kā notiek atlase.

1. Vai Latvijas vidusskolu absolventi pamatstudiju programmās tiek uzņemti
   konkursa kārtībā (pēc CE rezultātiem vai cita vērtējuma), vai visi, kas
   izpilda prasības, līdz vietu skaits ir aizpildīts?
2. Vai kādās pamatstudiju programmās Latvijas reflektantiem ir
   iestājpārbaudījumi (tests, pārrunas)? Ja jā — kurās?

Būsim pateicīgi par precizējumu.

Ar cieņu,
<vārds, uzvārds>
```

### RAI, TSI, LMA, EKA, LKA (+ с 2026-10-25: DMK, RTK, UCAK, LJK, RSU SKMK, SSE Riga, RGSL, LNAA, LU RMK) — как отбирают и какие ЦЭ нужны

Добавлено 2026-10-23. Одно письмо, адреса — отдельно каждому учреждению.

Адреса (проверено 2026-10-25 на сайтах, которые разрешают обход ИИ-агентам;
отдельный адрес приёмной комиссии нашёлся не везде — тогда общий):

| Учреждение | Адрес | Где указан |
|---|---|---|
| RAI | `manager@rai.lv` | страница «Uzņemšana 2026/2027» |
| EKA | `sic@eka.edu.lv` | главная augstskola.lv (студенческий информационный центр) |
| LKA | `lka@lka.edu.lv` | главная, общий |
| DMK | `info@dmk.lv` | «Kontakti», общий |
| LNAA | `studijas@mil.lv` | главная naa.mil.lv |
| LU RMK | `koledza@rmkoledza.lv` | главная колледжа |
| SSE Riga | `office@sseriga.edu` | главная, общий |
| TSI, LMA | найти вручную | сайты закрыты для ИИ-агентов |
| RTK, UCAK, RGSL | найти вручную | адреса на страницах не нашёл (вероятно, выводятся скриптом) |
| LJK | найти вручную | сайт не открылся (ошибка 522) |
| RSU SKMK | найти вручную | сайт с ошибкой сертификата — не открывал |

**Зачем.** У остальных вузов единой подачи и частных вузов требования к ЦЭ и
тип отбора взяты из правил приёма (`requirements_private.py`,
`docs/checks/REQUIREMENTS-REVIEW.md`). У этих пяти не получилось: RAI — в
правилах не сказано, как отбирают в бакалавриат; TSI и LMA — сайты закрыты для
ИИ-агентов в `robots.txt`, я их не читал; EKA — заявления через отдельный портал,
правил на сайте не нашёл; LKA — страниц с правилами приёма не нашёл. Если правила
опубликованы, хватит и ссылки на них в ответе.

```
Kam: <adrese>
Tēma: Jautājums par uzņemšanas kārtību pamatstudiju programmās 2027./2028. gadā

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās. Lūdzam precizēt divus jautājumus par uzņemšanu Jūsu
pamatstudiju (bakalaura un īsā cikla) programmās:

1. Kā notiek atlase — konkursa kārtībā pēc centralizēto eksāmenu rezultātiem,
   pēc iestājpārbaudījumiem (kurās programmās?), vai tiek uzņemti visi, kas
   izpilda prasības?
2. Kuri centralizētie eksāmeni ir obligāti (piemēram, latviešu valoda,
   matemātika, svešvaloda — un vai svešvaloda var būt jebkura)?

Ja uzņemšanas noteikumi ir publicēti, pietiks ar saiti uz tiem.

Ar cieņu,
<vārds, uzvārds>
```

### BSA, BVK, RBK — срок публикации правил 2027/28

Добавлено 2026-12-12 (решение владельца: «Да, допиши»). Проверено в тот же день: на
страницах приёма стоят только правила 2026/27. RNU задан тот же вопрос третьим пунктом его
письма. РТУ не спрашиваем — правила 2027/28 вышли (Senāts 23.11.2026, Nr. 707).

Адреса: BVK — `bvk@bvk.lv`, RBK — `rck@rck.lv` (страницы приёма). У BSA адрес приёмной
комиссии на странице [Kontakti](https://bsa.edu.lv/index.php/lv/par-bsa/kontakti-bsa.html)
скрыт от автоматических программ — скопировать вручную; телефон +371 67100610.

**BSA**

```
Kam: <adrese no bsa.edu.lv lapas “Kontakti”, sadaļa “Uzņemšanas komisija”>
Tēma: Uzņemšanas noteikumi 2027./2028. studiju gadam

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās un koledžās. Jūsu mājaslapā šobrīd atrodam
uzņemšanas noteikumus 2026./2027. mācību gadam.

1. Kad plānojat publicēt uzņemšanas noteikumus 2027./2028. studiju gadam?

2. No kura datuma varēs reģistrēties studijām 2027./2028. studiju gadā?

Ja noteikumi jau ir publicēti, būsim pateicīgi par saiti uz tiem.

Ar cieņu,
StudyPick (studypick.eu)
studypickeu@gmail.com
```

**BVK**

```
Kam: bvk@bvk.lv
Tēma: Uzņemšanas noteikumi 2027./2028. studiju gadam

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās un koledžās. Jūsu mājaslapā šobrīd atrodam
uzņemšanas noteikumus 2026./2027. studiju gadam (apstiprināti 2026. gada
11. maijā).

1. Kad plānojat publicēt uzņemšanas noteikumus 2027./2028. studiju gadam?

2. No kura datuma varēs reģistrēties studijām 2027./2028. studiju gadā?

Ja noteikumi jau ir publicēti, būsim pateicīgi par saiti uz tiem.

Ar cieņu,
StudyPick (studypick.eu)
studypickeu@gmail.com
```

**RBK**

```
Kam: rck@rck.lv
Tēma: Uzņemšanas noteikumi 2027./2028. studiju gadam

Labdien!

Veidojam bezmaksas informatīvu portālu Latvijas skolu absolventiem par
uzņemšanu augstskolās un koledžās. Jūsu mājaslapā šobrīd atrodam
informāciju par ziemas uzņemšanu 2026./2027. studiju gadā.

1. Kad plānojat publicēt uzņemšanas noteikumus 2027./2028. studiju gadam?

2. No kura datuma varēs reģistrēties studijām 2027./2028. studiju gadā?

Ja noteikumi jau ir publicēti, būsim pateicīgi par saiti uz tiem.

Ar cieņu,
StudyPick (studypick.eu)
studypickeu@gmail.com
```

## После ответа

Когда ответ придёт, пришлите мне его текст (или файл) — я:

1. сохраню его рядом с документом-источником (`docs/source-documents/<вуз>/`)
   как ещё одну часть протокола источника;
2. если ответ снимает неопределённость — расширю `pipeline/src/formulas_*.py`
   (для РТУ отдельно нужен признак «программа → направление», это не только
   про формулу, см. письмо РТУ выше);
3. если ответ не снимает — переведу соответствующие блоки в состояние
   «спорно» (план, пункт 03, следующая неделя) с причиной и ссылкой на ответ,
   а не оставлю прозой в комментариях кода.
