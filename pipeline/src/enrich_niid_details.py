"""Диплом, квалификация и описание программы — со страницы программы в NIID.lv.

Комментарий владельца к USER-STORIES (2026-09-30): на карточке программы
нужны описание и название получаемого диплома. Решение 2026-10-01: брать
автоматически, показывать с пометкой «извлечено автоматически».

Обычный сбор (sources/niid_*.py, sources/via.py) читает только СПИСКИ
программ. Этот скрипт открывает страницу каждой программы — там есть поля,
которых в списке нет:

  Grāds                      -> programme.degree_awarded_lv
  Profesionālā kvalifikācija -> programme.qualification_lv
  Izglītības dokuments       -> programme.diploma_document_lv
  Programmas apraksts        -> programme.description_lv (начало, см. ниже)
  Licence / akreditācija     -> programme.accreditation_valid_until
  Ilgums                     -> programme.duration_years, только где он пуст
  Mācību/studiju maksa       -> programme.funding_type, только у вузов из
                                FUNDING_FROM_NIID (на их сайтах этого нет);
                                с ключом --fees — и цена за год (niid_fee.py)

Отдельный скрипт, а не часть main.py: у niid.lv в robots.txt пауза 10
секунд между страницами (polite.py её соблюдает): на 242 страницы это 40
минут одного ожидания (замер 2026-10-03) плюс загрузка самих страниц. Диплом и описание меняются редко, поэтому обход идёт раз в
месяц (.github/workflows/enrich-niid.yml), а не каждую неделю.

  python src/enrich_niid_details.py                 # показать, что будет записано
  python src/enrich_niid_details.py --apply         # записать
  python src/enrich_niid_details.py --limit 5       # только первые 5 страниц
  python src/enrich_niid_details.py --all --apply   # перечитать и уже заполненные
  python src/enrich_niid_details.py --fees --apply  # записать и плату за год
  python src/enrich_niid_details.py --selftest      # самотест без сети и базы

Берутся программы, для которых известна страница в NIID: либо программа
оттуда и собрана (programme.source_url), либо её страницу нашёл по
латышскому названию match_niid_by_name.py: до 2026-12-14 он писал её в
programme.details_source_url (РТУ, RAI, Ventspils, LNAA, Lutera), теперь — в
programme.niid_url (ЛУ, RSU, LKA и другие, у кого details_source_url занят
английской страницей вуза). Во втором случае дата чтения пишется в
niid_extracted_at, а английское описание и его источник не трогаются.

Описание сохраняется НЕ целиком, а началом (DESCRIPTION_LIMIT знаков, до
конца предложения): это авторский текст вуза, а не факт. На карточке рядом
с ним стоит ссылка на полный текст в NIID.

Правило 6 CLAUDE.md эти поля не затрагивает — подтверждения человеком они
не требуют; verified_at не трогается.
"""

from __future__ import annotations

import re
import sys
from datetime import date, datetime, timedelta, timezone

from niid_fee import FEE_FROM_NIID, yearly_fee
from sources.niid_colleges import _duration_years

NIID_PROGRAMME_PATH = "niid.lv/niid_search/program/"

# Сборщики, чьи страницы не говорят, есть ли бюджетные места. До 2026-12-24 они
# писали «платно», и сайт показывал «Maksas studijas» у государственных вузов.
FUNDING_FROM_NIID = ("sources.lka", "sources.lma", "sources.jvlma", "sources.du")


def funding_from_fields(fields: dict[str, dict[str, str]]) -> str | None:
    """«Valsts budžets vai par maksu: …» -> both; нет ни бюджета, ни платы -> None."""
    fee = ((fields.get("Mācību/studiju maksa") or {}).get("text") or "").lower()
    budget, paid = "budžet" in fee, "maks" in fee or "eur" in fee
    return "both" if budget and paid else "budget" if budget else "paid" if paid else None


# Сколько дней сведения считаются свежими: при обычном запуске страница
# перечитывается, только если прошло больше.
# 25, а не 30: скрипт идёт раз в месяц, 2-го числа. При пороге 30 страница,
# прочитанная 2 ноября, 2 декабря ещё «свежая» (прошло ровно 30 дней), и
# обновление выходило раз в два месяца (аудит 2026-10-04).
REFRESH_AFTER_DAYS = 25

# Сколько знаков описания сохраняется (см. пояснение в начале файла).
DESCRIPTION_LIMIT = 600

# Строки таблицы на странице программы: <td class="lo_label"> — подпись,
# <td class="lo_value"> — значение. Ссылки внутри значения убираются: в
# поле квалификации это «Standarts / kvalifikācijas prasības», к названию
# квалификации не относящееся.
EXTRACT_JS = r"""
() => {
  const fields = {};
  for (const row of document.querySelectorAll('tr')) {
    const label = row.querySelector('td.lo_label');
    const value = row.querySelector('td.lo_value');
    if (!label || !value) continue;
    const clone = value.cloneNode(true);
    for (const link of clone.querySelectorAll('a')) link.remove();
    fields[label.innerText.trim()] = {
      text: value.innerText.trim(),
      withoutLinks: clone.innerText.trim(),
    };
  }
  return fields;
}
"""


def clean_line(text: str | None) -> str | None:
    """Одна строка без хвостовой пунктуации и лишних пробелов; пусто -> None."""
    if not text:
        return None
    cleaned = re.sub(r"\s+", " ", text).strip().rstrip(";,").strip()
    # у составных квалификаций NIID пишет «A ; B» — пробел перед «;» лишний
    cleaned = re.sub(r"\s+;", ";", cleaned)
    return cleaned or None


def parse_accreditation(text: str | None) -> date | None:
    """«Studiju virziens akreditēts līdz 26.10.2029.» -> 2029-10-26."""
    if not text:
        return None
    match = re.search(r"akreditēt\w*\s+līdz\s+(\d{1,2})\.(\d{1,2})\.(\d{4})", text)
    if not match:
        return None
    day, month, year = (int(part) for part in match.groups())
    try:
        return date(year, month, day)
    except ValueError:
        return None


# Первой строкой описания NIID ставит объявление о приёме: «Ziemas uzņemšana
# (Liepājā): 05.01.2027. - 25.01.2027.». Срок подачи без подтверждения человеком
# на сайт не выходит (правило 6 CLAUDE.md), а в описании он ещё и устаревает
# молча — поэтому строка отбрасывается. Сроки живут в application_round.
_INTAKE_DATE = r"\d{1,2}\.\s?\d{1,2}\.\s?\d{4}\.?"
_INTAKE_LINE_RE = re.compile(
    rf"\s*[^\n.:]*uzņemšana[^\n:]*:\s*(?:no\s+)?{_INTAKE_DATE}\s*(?:[-–—]|līdz)\s*{_INTAKE_DATE}[ \t]*(?:\n|$)", re.I
)


def without_intake_dates(text: str) -> str:
    """Описание без строк о сроках приёма в его начале."""
    while match := _INTAKE_LINE_RE.match(text):
        text = text[match.end() :]
    return text.lstrip()


# Первое предложение — до точки, за которой пробел или конец; точка в дате и в
# «2023./2024.» предложение не кончает.
_FIRST_SENTENCE_RE = re.compile(r"\s*(.+?[^\d\s]\.)(?=\s|$)", re.S)


def without_past_intake(text: str, year: int) -> str:
    """Описание без первого предложения о приёме, который уже прошёл.

    «2023./2024. akadēmiskajā gadā uzņemšana notiek tikai angļu valodas plūsmā»
    стояло в NIID и в декабре 2026 года (ЛУ, антропология). Предложение о
    текущем или будущем годе остаётся: «2026./2027. gadā uzņemšana nav plānota»."""
    match = _FIRST_SENTENCE_RE.match(text)
    if match and re.search("uzņemšan", match[1], re.I):
        years = [int(found) for found in re.findall(r"20\d\d", match[1])]
        if years and max(years) <= year:
            return text[match.end() :].lstrip()
    return text


def excerpt(text: str | None, limit: int = DESCRIPTION_LIMIT) -> str | None:
    """Начало описания: не длиннее limit, по возможности до конца предложения."""
    if not text:
        return None
    # абзацы сохраняем, пробелы внутри абзаца схлопываем
    paragraphs = [re.sub(r"[ \t]+", " ", part).strip() for part in re.split(r"\n\s*\n", text)]
    cleaned = "\n\n".join(part for part in paragraphs if part)
    if not cleaned:
        return None
    if len(cleaned) <= limit:
        return cleaned
    cut = cleaned[:limit]
    # Последнее окончание предложения в пределах лимита — если оно не в самом
    # начале. Точка после цифры — номер пункта или порядковое числительное
    # («ietvarstruktūras 6. līmenim»), а не конец: так обрывались 26 описаний.
    # Одна буква перед точкой — сокращение («u. c.»).
    ends = [match.end() for match in re.finditer(r"[^\d\s]{2}[.!?](?=\s)", cut)]
    if ends and ends[-1] > limit // 2:
        kept = cut[: ends[-1]].strip()
        # подзаголовок без текста под ним: «…\n\nKo es studēšu?»
        return re.sub(r"\n\s*[^\n]{1,40}\?$", "", kept).strip()
    return cut.rsplit(" ", 1)[0].strip() + "…"


def details_from_fields(fields: dict[str, dict[str, str]]) -> dict[str, object]:
    """Поля страницы NIID -> значения колонок programme (без служебных)."""

    def text(label: str, key: str = "text") -> str | None:
        return (fields.get(label) or {}).get(key)

    accreditation = parse_accreditation(text("Licence / akreditācija"))
    return {
        "degree_awarded_lv": clean_line(text("Grāds")),
        "qualification_lv": clean_line(text("Profesionālā kvalifikācija", "withoutLinks")),
        "diploma_document_lv": clean_line(text("Izglītības dokuments")),
        "description_lv": excerpt(
            without_past_intake(without_intake_dates(text("Programmas apraksts") or ""), datetime.now(timezone.utc).year)
        ),
        "accreditation_valid_until": accreditation.isoformat() if accreditation else None,
    }


def fee_update(row: dict, fee_text: str) -> float | None:
    """Плата за год, которую надо записать программе; None — не трогать.

    Подтверждённое человеком не меняется. Чужая цена (со страницы вуза)
    остаётся: из NIID заполняется только пустое место, а обновляется цена лишь
    у тех сборщиков, которые её не дают (FEE_FROM_NIID)."""
    if row["verified_at"] or (row["tuition_fee_amount"] is not None and row["source_key"] not in FEE_FROM_NIID):
        return None
    fee = yearly_fee(fee_text, row["language_of_instruction"], row["study_mode"])
    return fee if fee != row["tuition_fee_amount"] else None


# На странице ЛУ два варианта, два и четыре семестра: одно число обмануло бы.
DURATION_VARIES = {"computer-science-master"}


def duration_update(row: dict, text: str) -> float | None:
    """Срок обучения для программы, у которой его нет; None — не трогать.

    Берётся срок формы обучения этой программы и только если он один:
    «1,5 vai 2 gadi» остаётся пустым."""
    if row["duration_years"] is not None or row["slug"] in DURATION_VARIES:
        return None
    if re.search(r"\bvai\b|\blīdz\b|\d\s*[-–/]\s*\d", text):
        return None
    values = set()
    for part in re.split(r"[;.]\s|,\s", text):
        part_time = "nepilna" in part.lower()
        full_time = re.search(r"(?<!ne)pilna", part.lower()) is not None
        if (part_time and row["study_mode"] == "full_time") or (full_time and row["study_mode"] == "part_time"):
            continue
        if years := _duration_years(part):
            values.add(years)
    return values.pop() if len(values) == 1 else None


def beside_site(update: dict[str, object], row: dict, now: datetime) -> dict[str, object]:
    """Что записать программе, у которой есть и страница вуза, и страница NIID.

    Источник и дата — в колонки NIID. Срок аккредитации пишут и сборщики
    вузов: берётся более поздний — прежний срок значит, что один из источников
    ещё не видел новой аккредитации. Разница в один день — не новая аккредитация:
    Turība пишет «до 14 декабря», NIID «до 15.12», и дата менялась бы при
    каждом сборе туда и обратно."""
    values = {**update, "niid_extracted_at": now.isoformat()}
    known, found = row["accreditation_valid_until"], values.get("accreditation_valid_until")
    if known and found and date.fromisoformat(str(found)) <= date.fromisoformat(str(known)[:10]) + timedelta(days=1):
        del values["accreditation_valid_until"]
    return values


def is_due(extracted_at: str | None, now: datetime) -> bool:
    """Пора ли перечитать страницу."""
    if extracted_at is None:
        return True
    parsed = datetime.fromisoformat(extracted_at.replace("Z", "+00:00"))
    return now - parsed > timedelta(days=REFRESH_AFTER_DAYS)


def main(apply: bool, everything: bool, limit: int | None, fees: bool = False) -> None:
    from dotenv import load_dotenv
    from playwright.sync_api import sync_playwright

    import polite
    from db import fetch_all, get_service_client
    from db_retry import execute

    load_dotenv()
    polite.install()  # честный User-Agent и пауза из robots.txt (у niid.lv — 10 с)
    client = get_service_client()
    now = datetime.now(timezone.utc)

    # Страница NIID известна двумя путями:
    #   source_url         — программа и собрана из NIID (sources/niid_*.py, via.py);
    #   details_source_url — программа собрана с сайта вуза, а её страницу в
    #                        NIID нашёл match_niid_by_name.py по названию;
    #   niid_url           — то же, но details_source_url занят страницей вуза.
    pattern = f"*{NIID_PROGRAMME_PATH}*"
    try:
        rows = fetch_all(
            lambda: client.table("programme")
            .select("id, slug, name_lv, source_key, source_url, details_source_url, details_extracted_at, niid_url, niid_extracted_at, "
                "accreditation_valid_until, language_of_instruction, study_mode, tuition_fee_amount, duration_years, verified_at")
            .or_(f"source_url.like.{pattern},details_source_url.like.{pattern},niid_url.not.is.null")
            .order("id")
        )
    except Exception as exc:  # noqa: BLE001
        # Колонки появляются миграцией 20261003120000_programme_details.sql,
        # а миграции в этом проекте применяет владелец вручную (Studio).
        print(
            "Не удалось прочитать programme.niid_url / niid_extracted_at — "
            "проверьте, применена ли миграция "
            f"supabase/migrations/20261214120000_programme_niid_url.sql. ({type(exc).__name__}: {exc})"
        )
        sys.exit(1)

    def niid_url(row: dict) -> str:
        """Адрес страницы NIID для программы: найденный по названию важнее."""
        if row["niid_url"]:
            return row["niid_url"]
        details = row["details_source_url"] or ""
        return details if NIID_PROGRAMME_PATH in details else row["source_url"]

    # Одна страница NIID может давать несколько программ каталога (latviešu и
    # angļu поток, разные города) — страницу открываем один раз.
    by_url: dict[str, list[dict]] = {}
    for row in rows:
        # без срока (а с --fees и без цены) программа читается, даже если остальное ещё свежее
        lacking = row["duration_years"] is None or (fees and row["tuition_fee_amount"] is None)
        if everything or lacking or is_due(row["niid_extracted_at" if row["niid_url"] else "details_extracted_at"], now):
            by_url.setdefault(niid_url(row), []).append(row)

    urls = sorted(by_url)[:limit] if limit else sorted(by_url)
    print(
        f"программ со страницей в NIID: {len(rows)}; страниц к обходу: {len(urls)}"
        + ("" if apply else " (сухой прогон — запись только с --apply)")
    )

    written = 0
    empty = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for url in urls:
            try:
                page.goto(url, wait_until="domcontentloaded")
                fields = page.evaluate(EXTRACT_JS)
            except Exception as exc:  # noqa: BLE001
                print(f"ОШИБКА {url}: {type(exc).__name__}: {exc}")
                continue

            details = details_from_fields(fields)
            if not any(details.values()):
                # страница без таблицы программы (удалена из NIID?) — не пишем
                # пустоту поверх прежних значений
                empty += 1
                print(f"ПУСТО {url}")
                continue

            names = ", ".join(row["slug"] for row in by_url[url])
            print(
                f"{names}: grāds={details['degree_awarded_lv']!r}; "
                f"kvalifikācija={details['qualification_lv']!r}; "
                f"dokuments={details['diploma_document_lv']!r}; "
                f"akreditācija={details['accreditation_valid_until']}; "
                f"apraksts={len(details['description_lv'] or '')} zīmes"
            )

            fee_text = (fields.get("Mācību/studiju maksa") or {}).get("text") or ""
            new_fees = {row["id"]: fee for row in by_url[url] if fees and (fee := fee_update(row, fee_text))}
            for row in by_url[url]:
                if row["id"] in new_fees:
                    print(f"  плата {row['slug']}: {row['tuition_fee_amount']} -> {new_fees[row['id']]}")

            duration_text = (fields.get("Ilgums") or {}).get("text") or ""
            new_durations = {row["id"]: years for row in by_url[url] if (years := duration_update(row, duration_text))}
            for row in by_url[url]:
                if row["id"] in new_durations:
                    print(f"  срок {row['slug']}: {new_durations[row['id']]}")

            if apply:
                # None не пишем: отсутствие поля на странице не должно стирать
                # значение, пришедшее из другого источника (например, срок
                # аккредитации от собственного сборщика вуза).
                update = {key: value for key, value in details.items() if value is not None}
                # с повтором при временном сбое базы: без него один ответ 502
                # обрывал обход на середине (аудит 2026-10-04)
                own = [row["id"] for row in by_url[url] if not row["niid_url"]]
                if own:
                    values = {**update, "details_source_url": url, "details_extracted_at": now.isoformat()}
                    execute(client.table("programme").update(values).in_("id", own))
                for row in by_url[url]:
                    if row["niid_url"]:
                        execute(client.table("programme").update(beside_site(update, row, now)).eq("id", row["id"]))
                funding = funding_from_fields(fields)
                funded = [row["id"] for row in by_url[url] if row["source_key"] in FUNDING_FROM_NIID]
                if funding and funded:
                    execute(client.table("programme").update({"funding_type": funding}).in_("id", funded))
                for programme_id, years in new_durations.items():
                    execute(client.table("programme").update({"duration_years": years}).eq("id", programme_id))
                for programme_id, fee in new_fees.items():
                    execute(client.table("programme").update({"tuition_fee_amount": fee}).eq("id", programme_id))
                written += len(by_url[url])
        browser.close()

    print(polite.report_and_reset())
    print(f"записано программ: {written}; пустых страниц: {empty}")


def selftest() -> None:
    assert excerpt("Pirmais teikums ir garš. Atbilst 6. līmenim un vēl", 45) == "Pirmais teikums ir garš."
    assert excerpt("Pirmais teikums ir garš.\n\nKo es studēšu?\n\n1. gads", 44) == "Pirmais teikums ir garš."
    moment = datetime(2026, 12, 14, tzinfo=timezone.utc)
    read = {"description_lv": "a", "accreditation_valid_until": "2027-08-05"}
    fresh = beside_site(read, {"accreditation_valid_until": "2030-01-18"}, moment)
    assert "accreditation_valid_until" not in fresh, "более поздний срок не затирается"
    assert fresh["niid_extracted_at"] == moment.isoformat() and "details_source_url" not in fresh
    one_day = beside_site(read, {"accreditation_valid_until": "2027-08-04"}, moment)
    assert "accreditation_valid_until" not in one_day, "дата вуза и NIID расходятся на день"
    assert beside_site(read, {"accreditation_valid_until": None}, moment)["accreditation_valid_until"] == "2027-08-05"
    assert beside_site(read, {"accreditation_valid_until": "2026-01-01"}, moment)["accreditation_valid_until"] == "2027-08-05"

    assert clean_line("  Profesionālā bakalaura diploms;  ") == "Profesionālā bakalaura diploms"
    assert clean_line("") is None and clean_line(None) is None
    assert clean_line("Vides speciālists (7. PKL) ; Dabas speciālists (7. PKL)") == "Vides speciālists (7. PKL); Dabas speciālists (7. PKL)"

    assert parse_accreditation("Studiju virziens akreditēts līdz 26.10.2029.") == date(2029, 10, 26)
    assert parse_accreditation("Studiju programma akreditēta līdz 1.6.2027") == date(2027, 6, 1)
    assert parse_accreditation("Licencēta") is None
    assert parse_accreditation("akreditēts līdz 31.02.2029.") is None, "несуществующая дата"

    assert excerpt("Īss apraksts.") == "Īss apraksts."
    long_text = "Pirmais teikums. " + "Otrais teikums ir garāks. " * 40
    cut = excerpt(long_text, 100)
    assert cut is not None and len(cut) <= 100 and cut.endswith("."), cut
    assert excerpt("vārds " * 200, 50).endswith("…"), "без точки — обрезка по слову с многоточием"
    assert excerpt("A.\n\n\n  B   C.") == "A.\n\nB C.", "абзацы сохраняются, пробелы схлопываются"
    assert excerpt("   ") is None

    for line in (
        "Ziemas uzņemšana: 5.10.2026. - 26.01.2027.",
        "Ziemas uzņemšana (pilna/ nepilna laika studijās): 01.11.2026. - 30.11.2026.",
        "Ziemas uzņemšana (pilna laika studijās; ir budžeta vietas): 05.01.2027. - 25.01.2027.",
        "Ziemas uzņemšana (Liepājā): 05.01.2027. - 25.01.2027.\nVasaras uzņemšana: 01.06.2027. - 30.06.2027.",
    ):
        assert without_intake_dates(f"{line}\n\nPar programmu.") == "Par programmu.", line
        assert without_intake_dates(line) == ""
    for kept in ("Uzņemšana notiek vasarā.", "Programma licencēta 05.01.2027.", "Uzņemšanas noteikumi 2027: skatīt lapā"):
        assert without_intake_dates(kept) == kept

    past = "2023./2024. akadēmiskajā gadā uzņemšana notiek tikai angļu valodas plūsmā.  Studenti atklāj."
    assert without_past_intake(past, 2026) == "Studenti atklāj."
    assert without_past_intake("Uzņemšana studiju programmā 2025./2026.akadēmiskajā gadā nenotiek.\n\nPar to.", 2026) == "Par to."
    for kept in ("2026./2027. gadā uzņemšana nav plānota. Par to.", "Programma licencēta 2020. gadā. Par to.", "Uzņemšana notiek visu gadu. A."):
        assert without_past_intake(kept, 2026) == kept

    fields = {
        "Grāds": {"text": "Profesionālais bakalaurs mehatronikā", "withoutLinks": "Profesionālais bakalaurs mehatronikā"},
        "Profesionālā kvalifikācija": {
            "text": "Mehatronikas inženieris (6. PKL) Standarts / kvalifikācijas prasības",
            "withoutLinks": "Mehatronikas inženieris (6. PKL) ",
        },
        "Izglītības dokuments": {"text": "Profesionālā bakalaura diploms;", "withoutLinks": "Profesionālā bakalaura diploms;"},
        "Licence / akreditācija": {"text": "Studiju virziens akreditēts līdz 26.10.2029.", "withoutLinks": ""},
    }
    details = details_from_fields(fields)
    assert details["degree_awarded_lv"] == "Profesionālais bakalaurs mehatronikā"
    assert details["qualification_lv"] == "Mehatronikas inženieris (6. PKL)", "ссылка на стандарт отброшена"
    assert details["diploma_document_lv"] == "Profesionālā bakalaura diploms"
    assert details["accreditation_valid_until"] == "2029-10-26"
    assert details["description_lv"] is None
    assert not any(details_from_fields({}).values()), "пустая страница — все значения пустые"

    def funding(text: str) -> str | None:
        return funding_from_fields({"Mācību/studiju maksa": {"text": text}})

    assert funding("Valsts budžets vai par maksu: 5000 EUR gadā (2026./27.)") == "both"
    assert funding("Budžets vai par maksu: (tiks precizēta uzņemšanas gadā)") == "both"
    assert funding("Valsts budžets") == "budget" and funding("7000 EUR gadā") == "paid"
    assert funding("Katoļu Baznīcas finansējums") is None and funding_from_fields({}) is None

    tsi = "Pilna laika – 3 gadi (latviešu, angļu valodā). Nepilna laika – 4 gadi (latviešu, angļu valodā)."
    empty = {"slug": "x", "study_mode": "full_time", "duration_years": None}
    assert duration_update(empty, tsi) == 3 and duration_update({**empty, "study_mode": "part_time"}, tsi) == 4
    assert duration_update(empty, "4 gadi un 6 mēneši") == 4.5 and duration_update(empty, "2,5 gadi") == 2.5
    assert duration_update({**empty, "duration_years": 2}, "3 gadi") is None, "срок вуза важнее"
    assert duration_update(empty, "1,5 vai 2 gadi") is None and duration_update(empty, "1,5 - 2 gadi") is None
    assert duration_update({**empty, "slug": "computer-science-master"}, "2 gadi") is None

    row = {"source_key": "sources.lma", "language_of_instruction": "lv", "study_mode": "full_time", "tuition_fee_amount": None, "verified_at": None}
    price = "Valsts budžets vai par maksu: 5000 EUR gadā (2026./27.)"
    assert fee_update(row, price) == 5000
    assert fee_update({**row, "tuition_fee_amount": 4500}, price) == 5000, "сборщик цены не даёт — обновляем"
    assert fee_update({**row, "tuition_fee_amount": 5000}, price) is None, "та же цена — писать нечего"
    assert fee_update({**row, "tuition_fee_amount": 4500}, "tiks precizēta") is None, "пусто не стирает"
    assert fee_update({**row, "verified_at": "2026-12-01"}, price) is None, "подтверждённое человеком"
    assert fee_update({**row, "source_key": "sources.lu", "tuition_fee_amount": 3500}, price) is None, "цена вуза важнее"
    now = datetime(2026, 10, 3, 12, 0, tzinfo=timezone.utc)
    assert is_due(None, now) is True
    assert is_due("2026-09-20T12:00:00+00:00", now) is False, "13 дней — свежо"
    assert is_due("2026-08-20T12:00:00+00:00", now) is True, "44 дня — пора"
    print("самотест пройден")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    args = sys.argv[1:]
    if "--selftest" in args:
        selftest()
    else:
        limit = int(args[args.index("--limit") + 1]) if "--limit" in args else None
        main(apply="--apply" in args, everything="--all" in args, limit=limit, fees="--fees" in args)
