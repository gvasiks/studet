"""Швеция: каталог первой ступени из открытого интерфейса Susa-navet (Skolverket).

Источник — https://api.skolverket.se/susa-navet/emil3, лицензия CC0, без ключа,
обновляется каждую ночь (высшее образование туда отдаёт UHR). Разведка —
docs/checks/SE-PHASE0-SOURCES.md, план — docs/PLAN-SWEDEN.md.

ШАГ 1 ПЛАНА: сборщик только читает и печатает сводку. В базу он не пишет, в
main.py не подключён.

Как устроены данные:
- educationEvent — предложение: семестр начала, язык, город, плата, код и срок
  подачи. Строка каталога — предложение;
- educationInfo — описание, на которое предложение ссылается полем education:
  название, уровень, программа или курс, объём, требования текстом.

Фильтров по семестру и уровню у интерфейса нет: сборщик читает всё и отбирает
сам. Берётся предложение с началом осенью нужного года, не отменённое, у
описания которого вид «program» и уровень «grund» (первая ступень) или
«grundavancerad» (пятилетние программы, на которые поступают со школы).

Круг подачи: по admissionRoundId, где он есть (IKHT27 — международный круг
бакалавриата), иначе по последнему дню подачи: январь — первый круг, апрель —
второй (национальный), другое — свой срок вуза. Одна программа в двух кругах —
два предложения; сводить их в одну карточку — шаг 6 плана.

Плата (tuitionFee) — для тех, кто не из ЕС.

Запуск (из папки pipeline):
  python src/sources/se_susa.py --selftest                       # без сети
  python src/sources/se_susa.py --events FILE --infos DIR        # с диска, без сети
  python src/sources/se_susa.py                                  # всё: ~70 запросов, ~300 МБ
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
import urllib.error
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import polite

API = "https://api.skolverket.se/susa-navet/emil3"
PAGE_SIZE = 2000
CACHE_DIR = Path(__file__).resolve().parent.parent.parent / ".cache" / "se_susa"
CACHE_DAYS = 7

FIRST_LEVEL = {"grund": "bachelor", "grundavancerad": "integrated"}
LANGUAGES = {"swe": "sv", "eng": "en"}
EXTENSION = "UHEventExtension"


class CatalogueChanged(RuntimeError):
    """Ответ не похож на ожидаемый — формат изменился, записывать нечего."""


@dataclass
class Row:
    slug: str
    event_id: str
    education_id: str
    provider: str
    names: dict[str, str]
    level: str
    credits: float | None
    language: str | None
    all_languages: list[str]
    city: str | None
    online: bool
    fee_first: float | None  # за первый семестр, для тех, кто не из ЕС
    fee_total: float | None
    application_code: str | None
    last_day: str | None
    round: str
    source_url: str | None
    degrees: list[str] = field(default_factory=list)


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def strings(value: object) -> dict[str, str]:
    """{"strings": [{"lang": "swe", "value": "…"}]} -> {"sv": "…"}."""
    result = {}
    for item in (value or {}).get("strings") or [] if isinstance(value, dict) else []:
        language = LANGUAGES.get(item.get("lang"), item.get("lang"))
        text = (item.get("value") or "").strip()
        if language and text:
            result.setdefault(language, text)
    return result


def admission_year(today: date) -> int:
    """С сентября каталог собирается на следующий учебный год."""
    return today.year + 1 if today.month >= 9 else today.year


def extension_of(event: dict) -> dict:
    return next((item for item in event.get("extensions") or [] if item.get("type") == EXTENSION), {})


def round_of(round_id: str | None, last_day: str | None) -> str:
    if round_id and round_id.startswith("IK"):
        return "international"
    if last_day and last_day[5:7] == "01":
        return "first"
    if last_day and last_day[5:7] == "04":
        return "second"
    return "own"


def check_list(data: object, section: str) -> tuple[list[dict], int]:
    """Страница списка: записи и число страниц."""
    if not isinstance(data, dict) or not isinstance(data.get(section), list) or not isinstance(data.get("page"), dict):
        raise CatalogueChanged(f"{section}: ответ не похож на список")
    for item in data[section]:
        if not isinstance(item, dict) or not isinstance(item.get("content"), dict) or not item.get("id"):
            raise CatalogueChanged(f"{section}: у записи нет id или content")
    return data[section], int(data["page"].get("totalPages") or 1)


def rows_of(events: list[dict], infos: dict[str, dict], year: int, skipped: Counter) -> list[Row]:
    rows = []
    for item in events:
        event = item["content"]
        extension = extension_of(event)
        period = (extension.get("startPeriod") or {}).get("period") or {}
        if period.get("semester") != "HT" or str(period.get("year")) != str(year):
            skipped["не с этой осени"] += 1
            continue
        if event.get("isCancelled") or item.get("status") != "ACTIVE":
            skipped["отменено"] += 1
            continue
        info_item = infos.get(event.get("education") or "")
        if info_item is None:
            skipped["нет описания"] += 1
            continue
        info = info_item["content"]
        if (info.get("configuration") or {}).get("code") != "program":
            skipped["курс, а не программа"] += 1
            continue
        levels = [FIRST_LEVEL.get((level or {}).get("code")) for level in info.get("educationLevels") or []]
        level = next((value for value in levels if value), None)
        if level is None:
            skipped["не первая ступень"] += 1
            continue

        names = strings(info.get("title"))
        languages = [LANGUAGES.get(code, code) for code in event.get("languageOfInstructions") or []]
        location = next(iter(event.get("locations") or []), {})
        place = strings(location.get("studyLocation"))
        city = place.get("sv") or place.get("en")
        fee = extension.get("tuitionFee") or {}
        application = event.get("application") or {}
        admission = extension.get("admissionDetails") or {}
        urls = {url.get("lang"): url.get("value") for url in (event.get("url") or {}).get("urls") or []}
        rows.append(
            Row(
                slug=f"{slugify(names.get('en') or names.get('sv') or '')[:60].strip('-')}-{slugify(item['id'].split('.', 2)[-1])}",
                event_id=item["id"],
                education_id=info_item["id"],
                provider=next(iter(event.get("providers") or []), ""),
                names=names,
                level=level,
                credits=(info.get("credits") or {}).get("credits"),
                language=languages[0] if languages else None,
                all_languages=languages,
                city=slugify(city) if city else None,
                online=bool(extension.get("itdistance")),
                fee_first=fee.get("first") if fee.get("value") else None,
                fee_total=fee.get("total") if fee.get("value") else None,
                application_code=application.get("code"),
                last_day=application.get("last"),
                round=round_of(admission.get("admissionRoundId"), application.get("last")),
                source_url=urls.get("eng") or urls.get("swe"),
                degrees=[text for degree in info.get("degrees") or [] for text in strings(degree).values()],
            )
        )
    return rows


def fetch(path: str, name: str, fresh: bool = False) -> object:
    cached = CACHE_DIR / name
    if not fresh and cached.exists() and time.time() - cached.stat().st_mtime < CACHE_DAYS * 24 * 3600:
        return json.loads(cached.read_text(encoding="utf-8"))
    try:
        with polite.open_url(f"{API}/{path}", timeout=180) as response:
            body = response.read()
    except urllib.error.HTTPError as error:
        raise CatalogueChanged(f"{path}: сервер ответил {error.code}") from None
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(body)
    return json.loads(body.decode("utf-8"))


def read_all(section: str, fresh: bool = False) -> list[dict]:
    """Все страницы раздела; ответы на диске неделю — оборванный сбор продолжается."""
    items: list[dict] = []
    page, pages = 0, 1
    while page < pages:
        data = fetch(f"{section}?schoolType=HS&size={PAGE_SIZE}&page={page}", f"{section}-{page}.json", fresh)
        chunk, pages = check_list(data, section)
        items.extend(chunk)
        print(f"se_susa: {section} — страница {page + 1} из {pages}", flush=True)
        page += 1
    return items


def collect(events: list[dict], infos: list[dict], year: int | None = None) -> list[Row]:
    year = year or admission_year(date.today())
    skipped: Counter = Counter()
    rows = rows_of(events, {item["id"]: item for item in infos}, year, skipped)
    print(f"se_susa: предложений {len(events)}, описаний {len(infos)}, приём на осень {year}")
    print("se_susa: не взято — " + ", ".join(f"{reason}: {count}" for reason, count in skipped.most_common()))
    return rows


def report(rows: list[Row]) -> None:
    print(f"\nстрок каталога: {len(rows)} | вузов: {len({row.provider for row in rows})}")
    for label, values in (
        ("вуз", [row.provider for row in rows]),
        ("уровень", [row.level for row in rows]),
        ("язык", ["+".join(row.all_languages) for row in rows]),
        ("круг", [row.round for row in rows]),
        ("последний день", [row.last_day for row in rows]),
        ("объём, hp", [row.credits for row in rows]),
        ("город", [row.city for row in rows]),
        ("онлайн", [row.online for row in rows]),
        ("плата вне ЕС указана", [row.fee_total is not None for row in rows]),
    ):
        print(f"{label}: {Counter(values).most_common(15)}")
    twins = Counter((row.provider, row.names.get("sv") or row.names.get("en")) for row in rows)
    print(f"одно название у нескольких предложений: {sum(1 for count in twins.values() if count > 1)}")
    slugs = Counter(row.slug for row in rows)
    print(f"повторы адресов: {[slug for slug, count in slugs.items() if count > 1][:10]}")
    for row in rows[:2]:
        print("пример:", row)


def _selftest() -> None:
    assert strings({"strings": [{"lang": "swe", "value": " Biologi "}, {"lang": "eng", "value": ""}]}) == {"sv": "Biologi"}
    assert strings(None) == {}
    assert round_of("IKHT27", "2027-01-15") == "international" and round_of(None, "2027-04-15") == "second"
    assert round_of(None, "2027-01-15") == "first" and round_of(None, "2027-02-22") == "own" and round_of(None, None) == "own"
    assert admission_year(date(2026, 12, 20)) == 2027

    def event(number: int, education: str, year: str = "2027", semester: str = "HT", **extra: object) -> dict:
        content = {
            "education": education,
            "providers": ["p.uoh.lu"],
            "isCancelled": False,
            "languageOfInstructions": ["eng"],
            "locations": [{"studyLocation": {"strings": [{"lang": "swe", "value": "Lund"}]}}],
            "url": {"urls": [{"lang": "eng", "value": f"https://lu.se/{number}"}]},
            "application": {"code": f"LU-{number}", "last": "2027-01-15"},
            "extensions": [{
                "type": EXTENSION,
                "startPeriod": {"period": {"year": year, "semester": semester}},
                "tuitionFee": {"first": 70000, "total": 420000, "value": True},
                "admissionDetails": {"admissionRoundId": "IKHT27"},
            }],
        }
        content.update(extra)
        return {"id": f"e.uoh.lu.x.{number}.20272", "status": "ACTIVE", "content": content}

    def info(name: str, level: str = "grund", configuration: str = "program") -> dict:
        return {
            "id": name,
            "content": {
                "title": {"strings": [{"lang": "swe", "value": f"Program {name}"}, {"lang": "eng", "value": f"Programme {name}"}]},
                "educationLevels": [{"code": level}],
                "configuration": {"code": configuration},
                "credits": {"credits": 180.0},
            },
        }

    infos = {item["id"]: item for item in (
        info("a"), info("b", level="grundavancerad"), info("c", level="avancerad"), info("d", configuration="kurs"),
    )}
    events = [
        event(1, "a"),  # бакалавриат, международный круг
        event(2, "b", application={"code": "LU-2", "last": "2027-04-15"},
              extensions=[{"type": EXTENSION, "startPeriod": {"period": {"year": "2027", "semester": "HT"}}}]),
        event(3, "c"),  # магистратура
        event(4, "d"),  # курс
        event(5, "a", semester="VT"),  # весна
        event(6, "a", isCancelled=True),
        event(7, "z"),  # описания нет
    ]
    skipped: Counter = Counter()
    rows = rows_of(events, infos, 2027, skipped)
    assert [row.event_id for row in rows] == ["e.uoh.lu.x.1.20272", "e.uoh.lu.x.2.20272"], rows
    assert dict(skipped) == {
        "не первая ступень": 1, "курс, а не программа": 1, "не с этой осени": 1, "отменено": 1, "нет описания": 1,
    }, skipped
    first, second = rows
    assert (first.level, first.round, first.city, first.language) == ("bachelor", "international", "lund", "en")
    assert (first.fee_first, first.fee_total, first.source_url) == (70000, 420000, "https://lu.se/1")
    assert (second.level, second.round, second.fee_total) == ("integrated", "second", None)
    assert first.slug == "programme-a-lu-x-1-20272"  # вуз, код и семестр из id предложения

    for broken in ([], {"educationEvents": {}}, {"educationEvents": [{"id": "x"}], "page": {}}):
        try:
            check_list(broken, "educationEvents")
        except CatalogueChanged:
            pass
        else:
            raise AssertionError("ожидалась ошибка CatalogueChanged")
    print("se_susa selftest: ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--events", help="файл со страницей предложений (без сети)")
    parser.add_argument("--infos", help="папка с описаниями, по файлу на описание (без сети)")
    parser.add_argument("--fresh", action="store_true", help="не брать ответы с диска")
    arguments = parser.parse_args()
    if arguments.selftest:
        _selftest()
        sys.exit(0)
    if arguments.events:
        loaded, _ = check_list(json.loads(Path(arguments.events).read_text(encoding="utf-8")), "educationEvents")
        described = [json.loads(path.read_text(encoding="utf-8")) for path in Path(arguments.infos or ".").glob("*.json")]
        report(collect(loaded, described))
    else:
        from dotenv import load_dotenv

        load_dotenv()
        report(collect(read_all("educationEvents", arguments.fresh), read_all("educationInfos", arguments.fresh)))
        print(polite.report_and_reset())
