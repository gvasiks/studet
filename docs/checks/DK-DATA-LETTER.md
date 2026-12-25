# Письмо в Uddannelses- og Forskningsstyrelsen — черновик

Составлено 2026-11-30. Отправляет владелец, со своей почты. Основание —
`docs/checks/DK-PHASE0-SOURCES.md`: в документации таблицы `Kot_Opslagsark_v2`
нет условий использования.

**Кому.** По поиску (2026-11-30, не проверено на официальной странице
контактов):
- `kot@ufm.dk` — вопросы о предложениях и процессе приёма (по старой
  инструкции для вузов, [viden.stil.dk](https://viden.stil.dk/download/attachments/161058851/udbud-videregaaende-uddannelse.pdf?api=v2));
- `ufs@ufm.dk` — общий адрес агентства (по документу о персональных данных,
  [viden.stil.dk](https://viden.stil.dk/download/attachments/17171427/UFS%20Behandling%20af%20personoplysninger.pdf?api=v2)).

Агентство, похоже, переезжает с `ufm.dk` на `ufsn.dk` — перед отправкой
сверить адреса на сайте. Проверено 2026-12-04: `ufm.dk` теперь переадресует на
`fudm.dk` (министерство), у агентства — `ufsn.dk`. Значит, почту искать на
странице контактов `ufsn.dk`. Адреса `@ufm.dk` могут уже не работать.

Поиск 2026-12-04 [поиск, не прочитано мной — сам `ufsn.dk` в этот вечер не
отвечал]: на странице агентства на `ufsn.dk` общая почта по-прежнему
указана как **`ufs@ufm.dk`**, телефон 7231 7800, адрес Haraldsgade 53,
2100 København Ø. Сотрудники пишут уже с `@ufsn.dk`, общего адреса на
`ufsn.dk` поиск не нашёл. Предлагаю: кому — **`ufs@ufm.dk`** (общий адрес
сам переадресуют в нужный отдел), копия — `kot@ufm.dk`. Перед отправкой
открыть страницу контактов `ufsn.dk` и сверить.

**Когда.** Сайт до 10 января закрыт (`SITE_CLOSED=1`), агентство по ссылке
увидит только вход по паролю (замечание владельца 2026-11-30: «чтобы показать,
что мы делаем, надо открыть сайт»). Варианты — в разделе «Когда отправлять» ниже.

**Язык.** Английский: датского у нас нет, а машинный перевод в официальном
письме хуже честного английского.

---

**Subject:** Reuse of the Kot_Opslagsark_v2 table on a free study-choice website

Dear Sir or Madam,

I run StudyPick (studypick.eu), a free, non-commercial website that helps
school leavers in the Baltic states and international applicants choose a
study programme. The website opens to the public on 10 January 2027 with
Latvia; Lithuania, Estonia and Denmark follow in 2027. [Если письмо уходит до
10 января: «Until then it is in closed testing — I am happy to give you access
or send screenshots.»]

We have found the REST table **Kot_Opslagsark_v2**, documented in
"REST API dokumentation for: Kot_Opslagsark_v2" on ufsn.dk. The documentation
does not state terms of use, so I would like to ask before we use it:

1. May we show data from this table (programme title, institution, type of
   programme, study start, whether the programme is taught in English, field
   group) on our public website, with a link to the Agency as the source and
   the date the data was retrieved?
2. May we retrieve the table automatically about once a month (more often
   only in June–July), with one request each time?
3. Is there a licence that applies (for example a Danish open-data licence),
   or a preferred way to credit the source?
4. May we show the admission quotients per programme from the annual
   "KOT hovedtal" Excel file on ufsn.dk, with a link to the Agency?
5. May we use the grade conversion tables for Latvia, Lithuania and Estonia
   from the Eksamenshåndbogen to show applicants an *estimate* of their
   quota 1 grade average, clearly marked as an estimate, with a link to the
   handbook and a note that the institution makes the official conversion?

We would not change the data, we would not sell it, and every value on our
pages is shown with its source and the date it was checked. We do not collect
applicants' data from your systems.

Thank you for your help.

Kind regards,
[имя владельца]
StudyPick, studypick.eu
[контактная почта]

---

**Решено владельцем 2026-11-30: «Ждём 5 января».** Сайт раньше не открываем;
письмо уходит после открытия, приписку в квадратных скобках из текста убрать.
Ответ нужен к КТ-N1 (28 февраля) — если к 15 февраля его нет, датский каталог
продолжаем строить за флагом, а открывать ли его без ответа — решение владельца.

Варианты, из которых выбирали:
- **после 10 января** (моё предложение): сайт открыт, ссылка работает; ответ
  нужен к КТ-N1 (28 февраля), а госорганы обычно отвечают за 2–4 недели —
  успеваем впритык;
- **сейчас**, с припиской о закрытой проверке и предложением дать доступ или
  снимки экрана — ответ придёт раньше, но первое впечатление слабее;
- открывать сайт раньше 10 января ради письма я не предлагаю: это латвийский
  запуск с его предрелизными проверками.

**После ответа:** записать ответ и дату в `docs/checks/DK-PHASE0-SOURCES.md`,
раздел 5. До ответа датский каталог строится локально, за флагом
предпросмотра; публиковать или нет до ответа — решение владельца.
