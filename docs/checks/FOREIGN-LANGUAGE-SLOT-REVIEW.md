# Замена английского в формулах балла

**Подтверждено владельцем 2026-11-30** («Запустил, подтверждаю все»): все четыре пачки и правило
«засчитывается лучший результат». Записано 52 слагаемых (`apply_formula_alternatives.py --apply`).

Решение владельца 2026-11-30 «замены из PDF». Поле `formula_term.alternatives` (миграция
`20261130120000_formula_term_alternatives.sql`): какие экзамены правила приёма разрешают вместо
CE по английскому. Правило 6: в базу пишется только после подтверждения, пачками по вузам.

Черновик составлен 2026-11-30 по дословным блокам программ (`formula.source_excerpt`), у Ventspils и
RTU — по PDF и странице правил. Только действующие формулы 2026/27 (у 26 заменённых формул ЛУ
2025/26 замены не ставятся).

**Правило расчёта (подтвердить вместе с первой пачкой):** если сдано несколько подходящих языков,
в балл идёт лучший результат с учётом коэффициента уровня. В правилах — «vai» («или»), выбор не
оговорён; лучший результат — то, что выбрал бы сам абитуриент.

«Иностранный язык» (svešvaloda) у RSU и RTU = английский, немецкий, французский или русский — языки,
по которым в Латвии сдают CE иностранного языка.

| Вуз | Формул | С заменой | Только английский |
|---|---|---|---|
| LU | 47 | 34 | 13 |
| RSU | 17 | 16 | 1 |
| VENTA | 9 | 0 | 9 |
| RTU | 2 | 2 | 0 |

## LU

Источник: LU rīkojums Nr. 1-4/506 (27.11.2025), `docs/source-documents/lu/uzn-prasibas-pamat-2026-27.pdf`.

| Программа | Язык обучения | Вместо английского | Цитата | Где |
|---|---|---|---|---|
| Accountancy and Finance (`accountancy-and-finance-lv-college`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Accounting, Analysis and Audit (`accounting-analysis-and-audit`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Art (`art-1`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Biology and biomedicine (`biology`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Business Administration (`business-administration-lv`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Business Process Management (`business-process-management-lv`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Communication Science (`communication-science`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Computer Science (`computer-science`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| E-business Management (`e-business-management`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Economics (`economics`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Environmental Science (`environmental-science`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Finance (`finance-lv`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Financial Management (`financial-management`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Geography (`geography`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Geoinformatics (`geoinformatics`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Geology (`geology`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| History and Archeology (`history-and-archeology`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Information Management (`information-management`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Labour Protection (`labour-protection-college`, ce) | lv | французский, русский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE krievu valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Latvian Studies (`latvian-studies`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Mathematician Statistician (`mathematician-statistician`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Mathematics (`mathematics`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Occupational Health and Safety at Work (`occupational-health-and-safety-at-work`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Optometry (`optometry-lv`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Philosophy (`philosophy`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Political Science (`political-science`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Preschool teacher (`preschool-teacher-college`, ce) | lv | французский, русский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE krievu valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Primary Education Teacher (`primary-education-teacher`, ce) | lv | французский, русский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE krievu valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Programming and Computer Network Administration (`programming-and-computer-network-administration-college`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Psychology (`psychology-1`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Research and protection of Cultural and Environmental Heritage (`research-and-protection-of-cultural-and-environmental-heritage`, ce) | lv | французский, немецкий, русский | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā, vai CE krievu valodā» | дословный блок программы (formula.source_excerpt) |
| Social work (in Rīga and UL branches) (`social-work-in-riga-and-ul-branches`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Sociology (`sociology`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Sports, Technology and Public Health (`sports-technology-and-public-health`, ce) | lv | французский, немецкий | «CE angļu valodā vai CE franču valodā, vai CE vācu valodā» | дословный блок программы (formula.source_excerpt) |
| Business Administration (`business-administration-en`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| Business Process Management (`business-process-management-en`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| Computer Science (`computer-science-en`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| Cultural and Social Anthropology (`cultural-and-social-anthropology-en`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| Cultural and Social Anthropology (`cultural-and-social-anthropology`, ce) | lv | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| English, European Languages and Business Studies (`english-european-languages-and-business-studies`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| Finance Management Information Systems (`finance-management-information-systems-en`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| Industrial Engineering and Management (`industrial-engineering-and-management-lv`, ce) | lv | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| Industrial Engineering and Management (`industrial-engineering-and-management-en`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| International Economics and Commercial Diplomacy (`international-economics-and-commercial-diplomacy-lv`, ce) | lv | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| International Economics and Commercial Diplomacy (`international-economics-and-commercial-diplomacy-en`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| International Finance (`international-finance-en`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |
| Optometry (`optometry-en`, ce) | en | — (только английский) | «CE angļu valodā» | дословный блок программы (formula.source_excerpt) |

## RSU

Источник: RSU 1-PB-9/36/2025 rev1, `docs/source-documents/rsu/uznemsanas-noteikumi-pamatstudijas-2026-27-rev1.pdf`.

| Программа | Язык обучения | Вместо английского | Цитата | Где |
|---|---|---|---|---|
| Dentistry (`dentistry-lv`, ce) | lv | немецкий, французский, русский (англоязычный поток: английский B2 — условие допуска (п. 7), не формула) | «CE vērtēj ums svešvalodā vai starptautiskas testēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Dentistry (`dentistry`, ce) | en | немецкий, французский, русский (англоязычный поток: английский B2 — условие допуска (п. 7), не формула) | «CE vērtēj ums svešvalodā vai starptautiskas testēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| International Business and Sustainable Economy (`international-business-and-sustainable-economy`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas tes- tēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| International Marketing and Advertising (`international-marketing-and-advertising`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas tes- tēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| International Relations - European Studies (`international-relations-european-studies`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas tes- tēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Journalism (`journalism`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas tes- tēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Law (`law`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas tes- tēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Medical Massage (Liepāja Branch) (`medical-massage-liepaja-branch`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas tes- tēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Multimedia Communication (`multimedia-communication`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas testēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Physician Assistant (Liepāja Branch) (`physician-assistant-liepaja-branch`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas tes- tēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Physiotherapy (`physiotherapy-0-lv`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas testē- šanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Psychology (`psychology-0`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas tes- tēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Public Relations (`public-relations`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas testēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Social Work (`social-work-0`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas tes- tēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Sports Coach (`sports-coach`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas testēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| Sports Coach (Liepāja branch) (`sports-coach-liepaja-branch`, ce) | lv | немецкий, французский, русский | «CE vērtējums svešvalodā vai starptautiskas testēšanas institūcijas pārbaudījuma vērtējums svešvalodā» | дословный блок программы (formula.source_excerpt) |
| International Business and Start-up Entrepreneurship (`international-business-and-start-up-entrepreneurship`, ce) | en | — (только английский) | «CE vērtējums angļu valodā vai starptautiskas testēšanas institūcijas pārbaudījuma vērtējums angļu valodā» | дословный блок программы (formula.source_excerpt) |

## VENTA

Источник: VeA Senāta lēmums Nr. 25-39, `docs/source-documents/venta/uznemsanas-noteikumi-2026-27-pielikums-2-grozits-06-2026.pdf`.

| Программа | Язык обучения | Вместо английского | Цитата | Где |
|---|---|---|---|---|
| Biznesa vadība (`biznesa-vadiba-bakalaurs`, ce) | lv | — (только английский) | «CE vai STIP angļu valodā» | PDF 1. pielikums, 11.–15. lpp. |
| Datorzinātnes (`datorzinatnes-bakalaurs`, ce) | lv | — (только английский) | «CE vai STIP angļu valodā» | PDF 1. pielikums, 11.–15. lpp. |
| Datorzinātnes (`datorzinatnes-bakalaurs-en`, ce) | en | — (только английский) | «CE vai STIP angļu valodā» | PDF 1. pielikums, 11.–15. lpp. |
| Elektronikas inženierija (`elektronika-bakalaurs`, ce) | lv | — (только английский) | «CE vai STIP angļu valodā» | PDF 1. pielikums, 11.–15. lpp. |
| Jaunuzņēmumu vadība (`jaunuznemumu-vadiba`, ce) | en | — (только английский) | «CE vai STIP angļu valodā» | PDF 1. pielikums, 11.–15. lpp. |
| Programmēšanas speciālists (`programmesanas-specialists`, ce) | lv | — (только английский) | «CE vai STIP angļu valodā» | PDF 1. pielikums, 11.–15. lpp. |
| Vadībzinātne (`vadibzinatne-en-full_time`, ce) | en | — (только английский) | «CE vai STIP angļu valodā» | PDF 1. pielikums, 11.–15. lpp. |
| Vadībzinātne (`vadibzinatne-lv-distance`, ce) | lv | — (только английский) | «CE vai STIP angļu valodā» | PDF 1. pielikums, 11.–15. lpp. |
| Valodas, saziņa un kultūrvide (`valodas-sazina-un-kulturvide`, ce) | lv | — (только английский) | «CE vai STIP angļu valodā» | PDF 1. pielikums, 11.–15. lpp. |

## RTU

Источник: RTU Senāta protokollēmums Nr. 697 (24.11.2025), https://www.rtu.lv/lv/studijas/uznemsana/uznemsanas-noteikumi/uznemsanas-noteikumi-pamatstudijas (прочитано 2026-11-30).

| Программа | Язык обучения | Вместо английского | Цитата | Где |
|---|---|---|---|---|
| Datorzinātne un organizāciju tehnoloģijas (`dbt-02c60`, ce) | en | немецкий, французский, русский | «CE procentu kopvērtējumu svešvalodā reizina ar koeficientu 1,00» | 31.7. punkts, 3) apakšpunkts |
| Vadīšana starptautiskos uzņēmumos (`ibx-02c60`, ce) | en | немецкий, французский, русский | «CE procentu kopvērtējumu svešvalodā reizina ar koeficientu 1,00» | 31.7. punkts, 3) apakšpunkts |

## Как подтвердить

Ответ «Подтверждаю ЛУ» (или RSU, Ventspils, RTU, или все сразу) — запись этой пачки в базу
скриптом `pipeline/src/apply_formula_alternatives.py`. Правило «лучший результат» подтверждается
вместе с первой пачкой. Строку с ошибкой назовите — исправлю до записи.
