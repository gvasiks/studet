# Письмо в Opetushallitus (OPH) — черновик

Составлено 2026-12-03. Отправляет владелец со своей почты, как письмо в Данию
(`docs/checks/DK-DATA-LETTER.md`). Основание — `docs/checks/FI-PHASE0-SOURCES.md`.

Каталог Финляндии письма не ждёт. Вики OPH прямо называет показ программ на
чужих сайтах целью интерфейса `/external` (раздел 1 того документа). Письмо
нужно для двух вещей:
1. **Письменное подтверждение**, что данные `/external` можно показывать.
   Лицензию данных я не нашёл, есть только лицензия кода EUPL.
2. **Прошлогодние проходные баллы.** Через `/external` их нет. Вузы публикуют
   их в PDF, у каждого в своём виде. `vipunen.fi` закрыт для роботов, кроме
   Googlebot. На странице OPH о национальных реестрах сказано, что у Vipunen
   есть открытый интерфейс (Vipunen API)
   [поиск 2026-12-03: [oph.fi, «Kansalliset rekisterit ja tietovarannot»](https://www.oph.fi/fi/tietoaineistot-ja-analyysit/kansalliset-rekisterit-ja-tietovarannot)].
   Есть ли в нём проходные — не проверял. Спрашиваю в письме, сам интерфейс
   не трогаю.

**Кому.**
- `kirjaamo@oph.fi` — официальный адрес OPH; запросы об информации OPH, по
  странице контактов, идут сюда [поиск 2026-12-03:
  [oph.fi, «Yhteystiedot»](https://www.oph.fi/fi/tietoa-meista/yhteystiedot)].
- Копия — `yhteisetpalvelut@opintopolku.fi`, адрес общих служб Opintopolku
  [поиск 2026-12-03: [oph.fi, «Opintopolun palvelukokonaisuus»](https://www.oph.fi/fi/palvelut/opintopolun-palvelukokonaisuus)].
- Повторный поиск 2026-12-04 подтверждает `kirjaamo@oph.fi`. Заодно: OPH
  объявил о слиянии с Kotimaisten kielten keskus (институт языков) и о
  перерывах в обслуживании на рубеже года
  ([oph.fi, новость 2025](https://www.oph.fi/fi/uutiset/2025/opetushallitus-ja-kotimaisten-kielten-keskus-yhdistyvat-asiakaspalvelussa-katkoksia));
  адреса почты, по той же новости, не меняются. Ответ в январе может
  задержаться — это ещё одна причина не ставить письмо на критический путь.

Оба адреса я знаю только из выдачи поиска, страницы сам не читал. Перед
отправкой сверить на сайте. Прежний черновой `opintopolku@oph.fi` из
`FI-PHASE0-SOURCES.md` поиском не подтвердился — его не использовать.

**Когда.** После открытия сайта 10 января, как датское. Финляндия должна быть
готова к 1 марта. Проходные из PDF вузов собираются вручную в любом случае,
так что ответ ничего не блокирует. Если он придёт с файлом или интерфейсом,
ручная работа сократится.

**Язык.** Английский — OPH ведёт англоязычный Studyinfo.

---

**Subject:** Use of Opintopolku /external data and admission score data on a free study-choice website

Dear Sir or Madam,

I run StudyPick (studypick.eu), a free, non-commercial website that helps
school leavers in the Baltic states, and international applicants, choose a
study programme. The website opened to the public on 10 January 2027 with
Latvia. Finland is planned for early March 2027, ahead of the joint
application to degree programmes in Finnish and Swedish.

For the Finnish catalogue we plan to use the public konfo-backend `/external`
interface. As the Opintopolku documentation describes, we send a Caller-Id
header and keep to the 30-second crawl delay in robots.txt. We retrieve the
data about once a month, more often during application periods.

1. The Opintopolku wiki says the `/external` interface can be used to show
   published study programmes on other websites. Could you confirm that we
   may show this data (programme names and descriptions, language of
   instruction, tuition fee, starting places, application periods, link to
   the application form) on our public website, with Opintopolku as the
   source and the retrieval date? Is there a licence or a preferred way to
   credit the source?
2. We would also like to show the lowest accepted scores of the previous
   year per application option (hakukohde), as a fact about the previous year
   with its source, never as a prediction for an individual applicant. Is
   this data available in a machine-readable form, for example through the
   Vipunen API or an Opintopolku interface, and may we use it?

We would not change the data or sell it, and we do not collect applicants'
data from your systems.

Thank you for your help.

Kind regards,
[имя владельца]
StudyPick, studypick.eu
[контактная почта]

---

**После ответа:** записать ответ и дату в `docs/checks/FI-PHASE0-SOURCES.md`,
раздел 1 (лицензия) и раздел 2 (проходные).
