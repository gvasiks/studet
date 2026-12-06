# ЛУ: плата для иностранцев 2027/28 — на подтверждение (2026-12-06)

**Почему.** На английских карточках ЛУ блок «Cost of a year» показывает подтверждённую плату 2026/27
(подтверждена 2026-11-15). С декабря страницы программ ЛУ пишут в поле год:
«Tuition fee per academic year (2027/2028): …» — у части программ цена выросла, и строка каталога
«Tuition fee» (её пишет сбор) уже показывает новую цену, а блок стоимости — старую.

**Как собрано.** `seed_programme_fees.py --only lu`, сухой прогон 2026-12-06. Скрипт теперь берёт учебный
год из подписи поля (`lu_fee_year`); без года в подписи — по дате чтения, как раньше (2026/27). Группы:
первая цена — «EU/EEA/Swiss citizens, EU Long-term resident permit holders and their family members»
(`eu_scope = eu_long_term_residents`), вторая — «citizens of other countries». Новые строки 2027/28
не заменяют строки 2026/27, а добавляются; сайт показывает самый поздний подтверждённый год.

## 1. 23 программы — год 2027/28 назван в подписи поля

Цены в евро за год: ЕС / остальные страны.

| Программа (slug) | 2026/27 (подтверждено) | 2027/28 (черновик) |
|---|---|---|
| asian-and-intercultural-studies | 2600 / 3500 | 2900 / 3500 |
| biotechnology-and-bioengineering | 4000 / 4600 | 4000 / 4600 |
| business-administration-en | 3100 / 3300 | 3400 / 4000 |
| business-administration-en-2-years-master | 3300 / 3300 | 3600 / 4200 |
| business-process-management-en | 4100 / 4100 | 4500 / 5100 |
| chemistry-en-master | 3700 / 4300 | 3700 / 4300 |
| cultural-and-social-anthropology-en | 2800 / 3000 | 3100 / 3700 |
| cultural-and-social-anthropology-en-master | 2800 / 3200 | 3100 / 3700 |
| cybersecurity-management-en-25-years-master | 3500 / 4600 | 4000 / 4600 |
| educational-sciences-en-master | 2700 / 4700 | 3000 / 3600 |
| english-studies-master | 2600 / 3900 | 2900 / 3500 |
| finance-management-information-systems-en | 3500 / 4800 | 4000 / 4600 |
| international-business-en-master | 2700 / 3200 | 3100 / 3700 |
| international-economics-and-commercial-diplomacy-en | 3400 / 3700 | 3700 / 4300 |
| international-finance-and-banking-en-2-years-master | 6500 / 6600 | 7300 / 7900 |
| linguistics-literature-and-regional-culture-studies-en-master | 2600 / 3900 | 2900 / 3500 |
| medicine-en | 13000 / 13600 | 13000 / 13600 |
| philology-en | 2600 / 3500 | 2900 / 3500 |
| process-design-in-arts-and-culture-en-master | 3000 / 5000 | 3300 / 3900 |
| project-management-en-master | 2800 / 3200 | 3100 / 3700 |
| psychology-en-master | 3700 / 4700 | 4000 / 4600 |
| sports-science-en-master | 2700 / 4600 | 3000 / 3600 |
| technology-innovation-and-design-for-education-en-master | 2800 / 4400 | 3100 / 3700 |

У трёх программ (Biotechnology and Bioengineering, Chemistry (EN) master, Medicine (EN)) цена не изменилась —
меняется только год. У восьми программ плата для остальных стран **снизилась** (например, Educational Sciences:
4700 → 3600) — так на страницах ЛУ.

## 2. Три программы — поле разбирается не автоматически

| Программа | Что на странице | Предлагаемая запись |
|---|---|---|
| `international-finance-en` (бакалавриат) | «Tuition fee per academic year (2027/2028) full-time - 6500 EUR for EU/EEA/Swiss citizens, EU Long-term resident permit holders and their family members. 7100 EUR for citizens of other countries.» — после года нет двоеточия, скрипт поле не видит | 2027/28: 6500 / 7100 (сейчас подтверждено 2026/27: 5800 / 5900) |
| `business-administration-en-15-years-master` | «Tuition fee per year: 3600 EUR … 4200 EUR for citizens of other countries»; год в поле **не назван**, строкой выше — «Number of study places for admission in 2027/2028» | 2027/28: 3600 / 4200 (сейчас 2026/27: 3300 / 3300) |
| `international-finance-and-banking-en-15-years-master` | «Tuition fee per year: 9200 EUR … 9800 EUR for citizens of other countries»; год не назван, строкой выше — приём 2027/2028 | 2027/28: 9200 / 9800 (сейчас 2026/27: 8200 / 8800) |

Год у двух последних — вывод из соседней строки страницы, а не из подписи цены.

## 3. Что не вошло

- 64 страницы пропущены, как и в ноябре: одна цена без групп, цены очной и заочной формы в одном поле,
  не по одной цене на группу. Две (`european-studies-and-economic-diplomacy-en-1-year-master`,
  `industrial-engineering-and-management-en`) не открылись в этом прогоне — повторить.
- У остальных программ с подтверждённой платой 2026/27 подпись поля года не называет и цена та же —
  ничего не меняется.

## 4. Решение владельца

**«Подтверждаю все 26»** (2026-12-06). Записано: `seed_programme_fees.py --only lu --apply` (черновики 2027/28), у 23 программ раздела 1 — `verified_at`; три программы раздела 2 записаны вручную сразу подтверждёнными, с цитатой страницы. Всего 52 строки 2027/28, публичный ключ видит все 52; снимок `verified-facts.json` — 388 строк платы. Строки 2026/27 остались в базе; сайт показывает 2027/28 (самый поздний подтверждённый год), с задержкой до пяти минут.
