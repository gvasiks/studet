"""Финляндия: каталог первой ступени из государственного каталога Opintopolku.

Источник — раздел /external сервера konfo-backend (ведёт Opetushallitus). Он
открыт без ключа и предназначен для показа программ на чужих сайтах, но
лицензия данных нигде не названа: docs/checks/FI-PHASE0-SOURCES.md, раздел 1.
План — docs/PLAN-FINLAND.md.

ШАГ 1 ПЛАНА: сборщик только читает и печатает сводку. В базу он не пишет, в
main.py не подключён.

Как устроены данные:
- koulutus — программа. У университетов она своя, у прикладных вузов (AMK)
  общая на всю страну: «Sairaanhoitaja (AMK)» одна на все вузы;
- toteutus — вариант программы: вуз, город, язык, плата;
- hakukohde — пункт приёма этого варианта: срок и условия;
- haku — сам приём (совместный, отдельный), к которому пункт относится.

Строка каталога = toteutus, в который на осень нужного года открыт хотя бы один
приём для выпускников школ. Не берутся: варианты без приёма на эту осень
(учёба с января — другой набор), перевод из другого вуза («Siirtohaku») и
приёмы только для тех, кто уже учился в вузе или в открытом университете.

Срок хранится на каждый приём: у одной программы их бывает несколько.

Пауза между запросами — 30 секунд (Crawl-delay в robots.txt, её соблюдает
polite.py). Программ около 520, полный сбор — больше четырёх часов. Поэтому
ответы лежат на диске (pipeline/.cache/fi_opintopolku), и оборванный сбор
продолжается с того же места.

Запуск (из папки pipeline):
  python src/sources/fi_opintopolku.py --selftest    # на встроенных примерах, без сети
  python src/sources/fi_opintopolku.py --limit 5     # первые пять программ
  python src/sources/fi_opintopolku.py --only OID    # одна программа
  python src/sources/fi_opintopolku.py               # всё, больше четырёх часов
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import unicodedata
import urllib.error
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import polite

API = "https://opintopolku.fi/konfo-backend/external"
# Каждый тип — отдельный запрос списка: по нему известен уровень.
LEVELS = {"kandi": "bachelor", "kandi-ja-maisteri": "bachelor", "amk-alempi": "college"}
PAGE_SIZE = 100
PROGRAMME_PAGE = "https://opintopolku.fi/konfo/{language}/toteutus/{oid}"
# Так просит вики OPH: <организация>.<система>.
CALLER = {"Caller-Id": "studypick.catalogue"}

CACHE_DIR = Path(__file__).resolve().parent.parent.parent / ".cache" / "fi_opintopolku"
CACHE_DAYS = 7

# Коды языка обучения. «3» — программа на двух государственных языках.
LANGUAGES = {"1": ["fi"], "2": ["sv"], "3": ["fi", "sv"], "4": ["en"]}
LANGUAGE_ORDER = ["fi", "sv", "en"]

# Приём для перевода между вузами: только для тех, кто уже учится. Отмечен
# либо у самого приёма, либо видом подачи.
TRANSFER = "haunkohdejoukontarkenne_1"
TRANSFER_KIND = "hakutapa_05"
# Предварительное образование, которого у выпускника школы нет: курсы
# открытого вуза, уже полученная степень. Если у приёма названы только эти коды,
# он не для выпускников (проверено 2026-12-14 на программе медсестёр: таких
# приёмов было больше половины). Названия кодов — из ответов каталога, 2026-12-16.
NOT_FOR_SCHOOL_LEAVERS = {
    "pohjakoulutusvaatimuskouta_115",  # Avoimen ammattikorkeakoulun opinnot
    "pohjakoulutusvaatimuskouta_118",  # Avoimen yliopiston opinnot
    "pohjakoulutusvaatimuskouta_106",  # Harkinnanvaraisuus tai erivapaus — особое решение вуза
    "pohjakoulutusvaatimuskouta_xx",  # Ei pohjakoulutusvaatimusta: одним кодом так отмечают приём по прежней учёбе
    "pohjakoulutusvaatimuskouta_101",  # Ammattikorkeakoulututkinto
    "pohjakoulutusvaatimuskouta_102",  # Alempi korkeakoulututkinto
    "pohjakoulutusvaatimuskouta_103",  # Ylempi korkeakoulututkinto
    "pohjakoulutusvaatimuskouta_108",  # Opisto- tai ammatillisen korkea-asteen tutkinto
    "pohjakoulutusvaatimuskouta_116",  # Ulkomainen korkeakoulututkinto (Bachelor)
    "pohjakoulutusvaatimuskouta_117",  # Ulkomainen korkeakoulututkinto (Master)
    "pohjakoulutusvaatimuskouta_119",  # Ylempi ammattikorkeakoulututkinto
    "pohjakoulutusvaatimuskouta_120",  # Lisensiaatin tutkinto
    "pohjakoulutusvaatimuskouta_121",  # Tohtorin tutkinto
}
# Закрытые приёмы, у которых коды обычные: узнаются только по названию
# (сбор 2026-12-15). Сравнение без учёта регистра, по всем языкам названия.
CLOSED_ADMISSIONS = (
    "avoimen väylän",  # после курсов открытого вуза; бывает и с кодом «общее право поступать»
    "css nepal",  # совместный приём с партнёром в Непале
    "for immigrants",  # Savonia: для иммигрантов, живущих в Финляндии
    "who live in finland",  # Lapland UAS: медсёстры, живущие в Финляндии
    "lukioväylä",  # для учеников финских лицеев-партнёров
    "valmentavan koulutuksen perusteella",  # после подготовительного курса вуза
    "fast track",  # Karelia: после «väylä»-учёбы в самом вузе
    "ekonomiguru",  # Hanken: путь через школьный конкурс
    "maol competition",  # Тампере: путь через финскую олимпиаду
    "svenska meriter",  # Hanken: по оценкам финско-шведской школы
)
# Начало учёбы осенью. Январский набор закрывается ещё осенью предыдущего года.
AUTUMN = "kausi_s"
JOINT_KIND = "hakutapa_01"
PUBLISHED = "julkaistu"


class CatalogueChanged(RuntimeError):
    """Ответ не похож на ожидаемый — формат изменился, записывать нечего."""


@dataclass
class Admission:
    """Один приём на программу."""

    oid: str
    name: str
    kind: str | None  # код способа подачи (hakutapa): совместный, отдельный…
    windows: list[tuple[str, str | None]]  # (открытие, закрытие), время финское
    places: int | None
    requires: list[str]  # кто может подавать — коды предварительного образования


@dataclass
class Row:
    slug: str
    university_oid: str
    university: dict[str, str]
    names: dict[str, str]
    level: str
    language: str | None
    all_languages: list[str]
    city: str | None
    duration_years: float | None
    degree: dict[str, str]
    fee_kind: str | None
    fee_amount: float | None
    source_url: str
    admissions: list[Admission] = field(default_factory=list)


def slugify(text: str) -> str:
    plain = unicodedata.normalize("NFD", text.lower())
    plain = "".join(ch for ch in plain if not unicodedata.combining(ch))
    out = "".join(ch if ch.isascii() and ch.isalnum() else "-" for ch in plain)
    return "-".join(part for part in out.split("-") if part)


def code(value: object) -> str:
    """«oppilaitoksenopetuskieli_4#2» -> «oppilaitoksenopetuskieli_4»: после
    решётки стоит номер редакции справочника, он меняется."""
    if isinstance(value, dict):
        value = value.get("koodiUri")
    return str(value or "").split("#")[0]


def texts(value: object) -> dict[str, str]:
    """Название на тех языках, на которых оно заполнено."""
    if not isinstance(value, dict):
        return {}
    return {lang: " ".join(value[lang].split()) for lang in ("fi", "sv", "en") if str(value.get(lang) or "").strip()}


def languages_of(toteutus: dict) -> list[str]:
    opetus = (toteutus.get("metadata") or {}).get("opetus") or {}
    found: set[str] = set()
    for item in opetus.get("opetuskieli") or []:
        found.update(LANGUAGES.get(code(item).rsplit("_", 1)[-1], []))
    return [language for language in LANGUAGE_ORDER if language in found]


def duration_of(toteutus: dict) -> float | None:
    opetus = (toteutus.get("metadata") or {}).get("opetus") or {}
    months = (opetus.get("suunniteltuKestoVuodet") or 0) * 12 + (opetus.get("suunniteltuKestoKuukaudet") or 0)
    return round(months / 12, 1) if months else None


def fee_of(toteutus: dict) -> tuple[str | None, float | None]:
    """Вид платы и сумма. «lukuvuosimaksu» платят только те, кто не из ЕС."""
    opetus = (toteutus.get("metadata") or {}).get("opetus") or {}
    fees = opetus.get("maksut") or []
    if not fees:
        return None, None
    kinds = sorted({str(fee.get("maksullisuustyyppi")) for fee in fees})
    amounts = [fee["maksunMaara"] for fee in fees if fee.get("maksunMaara") is not None]
    return "+".join(kinds), max(amounts) if amounts else None


def city_name(place: object) -> str | None:
    names = texts(((place or {}).get("paikkakunta") or {}).get("nimi")) if isinstance(place, dict) else {}
    return names.get("fi")


def starts_in_autumn(hakukohde: dict, year: int) -> bool:
    start = hakukohde.get("paateltyAlkamiskausi") or {}
    return code(start.get("kausiUri")) == AUTUMN and str(start.get("vuosi")) == str(year)


def is_transfer(haku: dict) -> bool:
    return code(haku.get("kohdejoukonTarkenne")) == TRANSFER or code(haku.get("hakutapa")) == TRANSFER_KIND


def is_closed(haku: dict) -> bool:
    names = " ".join(texts(haku.get("nimi")).values()).lower()
    return any(marker in names for marker in CLOSED_ADMISSIONS)


def for_school_leavers(hakukohde: dict) -> bool:
    """Коды не названы — не отсеиваем: молчание источника не запрет."""
    required = {code(item) for item in hakukohde.get("pohjakoulutusvaatimus") or []}
    return not required or bool(required - NOT_FOR_SCHOOL_LEAVERS)


def admission_year(today: date) -> int:
    """С сентября каталог собирается на следующий учебный год."""
    return today.year + 1 if today.month >= 9 else today.year


def check_programme(koulutus: object, oid: str) -> dict:
    if not isinstance(koulutus, dict):
        raise CatalogueChanged(f"программа {oid}: ответ не похож на карточку")
    missing = [name for name in ("nimi", "toteutukset", "hakukohteet", "haut") if name not in koulutus]
    if missing:
        raise CatalogueChanged(f"программа {oid}: в ответе нет {', '.join(missing)}")
    return koulutus


def rows_of(hit: dict, koulutus: dict, level: str, year: int, skipped: Counter) -> list[Row]:
    """hit — запись программы в поиске: только там у варианта назван вуз (в
    самой карточке вместо него бывает факультет)."""
    owners = {item["toteutusOid"]: item for item in hit.get("toteutukset") or []}
    haut = {haku["oid"]: haku for haku in koulutus["haut"]}
    by_toteutus: dict[str, list[dict]] = {}
    for hakukohde in koulutus["hakukohteet"]:
        by_toteutus.setdefault(str(hakukohde.get("toteutusOid")), []).append(hakukohde)

    rows = []
    for toteutus in koulutus["toteutukset"]:
        oid = toteutus["oid"]
        if toteutus.get("tila") != PUBLISHED:
            skipped["вариант не опубликован"] += 1
            continue
        points = [point for point in by_toteutus.get(oid, []) if point.get("tila") == PUBLISHED]
        if not points:
            skipped["нет приёма"] += 1
            continue
        points = [point for point in points if starts_in_autumn(point, year)]
        if not points:
            skipped["учёба не с этой осени"] += 1
            continue
        unknown = [point for point in points if point.get("hakuOid") not in haut]
        if unknown:
            raise CatalogueChanged(f"вариант {oid}: приём {unknown[0].get('hakuOid')} не описан в ответе")
        points = [point for point in points if not is_transfer(haut[point["hakuOid"]])]
        if not points:
            skipped["только перевод из другого вуза"] += 1
            continue
        points = [point for point in points if for_school_leavers(point)]
        if not points:
            skipped["только после учёбы в вузе"] += 1
            continue
        points = [point for point in points if not is_closed(haut[point["hakuOid"]])]
        if not points:
            skipped["только закрытый приём"] += 1
            continue
        owner = owners.get(oid)
        if owner is None:
            skipped["вуз не назван в поиске"] += 1
            continue

        languages = languages_of(toteutus)
        names = texts(toteutus.get("nimi")) or texts(koulutus["nimi"])
        base = texts(koulutus["nimi"])
        fee_kind, fee_amount = fee_of(toteutus)
        place = city_name(points[0].get("jarjestyspaikka")) or next(
            (city for city in map(city_name, toteutus.get("tarjoajat") or []) if city), None
        )
        degree: dict[str, list[str]] = {}
        for title in (koulutus.get("metadata") or {}).get("tutkintonimike") or []:
            for language, text in texts(title.get("nimi")).items():
                degree.setdefault(language, []).append(text)
        page_language = next((lang for lang in ("en", "fi", "sv") if lang in names), "fi")
        rows.append(
            Row(
                # номер варианта не меняется, а название бывает с годом и правится
                slug=f"{slugify(base.get('en') or base.get('fi') or base.get('sv') or '')[:60].strip('-')}-{int(oid.rsplit('.', 1)[-1])}",
                university_oid=owner["oppilaitosOid"],
                university=texts(owner.get("oppilaitosNimi")),
                names=names,
                level=level,
                language=languages[0] if languages else None,
                all_languages=languages,
                city=slugify(place) if place else None,
                duration_years=duration_of(toteutus),
                degree={language: "; ".join(items) for language, items in degree.items()},
                fee_kind=fee_kind,
                fee_amount=fee_amount,
                source_url=PROGRAMME_PAGE.format(language=page_language, oid=oid),
                admissions=[admission_of(point, haut[point["hakuOid"]]) for point in points],
            )
        )
    return rows


def admission_of(point: dict, haku: dict) -> Admission:
    # у пункта свои сроки, а если он живёт по расписанию приёма — сроки приёма
    windows = point.get("hakuajat") or haku.get("hakuajat") or []
    names = texts(haku.get("nimi"))
    return Admission(
        oid=point["oid"],
        name=names.get("en") or names.get("fi") or names.get("sv") or "",
        kind=code(haku.get("hakutapa")) or None,
        windows=[(window["alkaa"], window.get("paattyy")) for window in windows],
        places=((point.get("metadata") or {}).get("aloituspaikat") or {}).get("lukumaara"),
        requires=[code(item) for item in point.get("pohjakoulutusvaatimus") or []],
    )


def fetch(path: str, fresh: bool = False) -> Any:
    """Ответ каталога; недавний берётся с диска. Одна повторная попытка — на
    случай обрыва связи."""
    cached = CACHE_DIR / f"{slugify(path)}.json"
    if not fresh and cached.exists() and time.time() - cached.stat().st_mtime < CACHE_DAYS * 24 * 3600:
        return json.loads(cached.read_text(encoding="utf-8"))
    for attempt in (1, 2):
        try:
            with polite.open_url(f"{API}/{path}", headers=CALLER) as response:
                data = json.loads(response.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as error:
            # отказ (4xx) повтором не лечится
            if attempt == 2 or error.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            if attempt == 2:
                raise
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


def collect_hits() -> list[tuple[str, dict]]:
    """Все программы первой ступени: (уровень, запись поиска)."""
    result: dict[str, tuple[str, dict]] = {}
    for kind, level in LEVELS.items():
        page, total, found = 1, None, 0
        while total is None or found < total:
            data = fetch(f"search/koulutukset?koulutustyyppi={kind}&size={PAGE_SIZE}&page={page}&lng=en")
            if not isinstance(data, dict) or "total" not in data or "hits" not in data:
                raise CatalogueChanged(f"список программ ({kind}): нет total или hits")
            total = data["total"]
            if not data["hits"]:
                break
            for hit in data["hits"]:
                result.setdefault(hit["oid"], (level, hit))
            found += len(data["hits"])
            page += 1
        if not total or found != total:
            raise CatalogueChanged(f"список программ ({kind}): получено {found}, каталог называет {total}")
    return list(result.values())


def collect(limit: int | None = None, only: str | None = None, year: int | None = None) -> list[Row]:
    year = year or admission_year(date.today())
    hits = collect_hits()
    print(f"fi_opintopolku: программ в каталоге {len(hits)}, приём на {year} год", flush=True)
    if only:
        hits = [item for item in hits if item[1]["oid"] == only]
    # варианты есть не у каждой программы — такие не запрашиваем
    with_variants = [item for item in hits if item[1].get("toteutukset")]
    skipped: Counter = Counter({"программа без вариантов": len(hits) - len(with_variants)})
    rows: list[Row] = []
    failed: list[str] = []
    for number, (level, hit) in enumerate(with_variants[:limit], start=1):
        oid = hit["oid"]
        try:
            koulutus = check_programme(fetch(f"koulutus/{oid}?toteutukset=true&hakukohteet=true&haut=true"), oid)
        except urllib.error.HTTPError as error:
            # Сбой каталога на одной программе (500) не должен обрывать весь сбор.
            # Такая программа называется в сводке; записывая в базу, её строки
            # нельзя считать исчезнувшими.
            if error.code < 500:
                raise
            failed.append(oid)
            continue
        rows.extend(rows_of(hit, koulutus, level, year, skipped))
        if number % 20 == 0:
            print(f"fi_opintopolku: {number} из {len(with_variants)}, строк {len(rows)}", flush=True)
    print("fi_opintopolku: не взято — " + ", ".join(f"{reason}: {count}" for reason, count in skipped.items() if count))
    if failed:
        print(f"fi_opintopolku: каталог ответил ошибкой сервера, не прочитано {len(failed)}: " + ", ".join(failed))
    return rows


def report(rows: list[Row]) -> None:
    print(f"\nстрок каталога: {len(rows)} | вузов: {len({row.university_oid for row in rows})}")
    names = {row.university_oid: row.university.get("en") or row.university.get("fi") for row in rows}
    for oid, count in Counter(row.university_oid for row in rows).most_common():
        print(f"  {count:4}  {names[oid]}  {oid}")
    admissions = [admission for row in rows for admission in row.admissions]
    for label, column in (
        ("уровень", [row.level for row in rows]),
        ("язык", [row.language for row in rows]),
        ("языки обучения в данных", ["+".join(row.all_languages) for row in rows]),
        ("язык названия", ["+".join(row.names) for row in rows]),
        ("город", [row.city for row in rows]),
        ("лет", [row.duration_years for row in rows]),
        ("плата", [f"{row.fee_kind} {row.fee_amount}" for row in rows]),
        ("приёмов у программы", [len(row.admissions) for row in rows]),
        ("вид приёма", [a.kind for a in admissions]),
        ("последний день", [(a.windows[-1][1] or "без срока")[:10] if a.windows else "нет дат" for a in admissions]),
        ("кто может подавать", [item for a in admissions for item in a.requires]),
    ):
        print(f"{label}: {Counter(column).most_common(40)}")
    # Отдельные приёмы — по названиям: среди них бывают закрытые для наших
    # абитуриентов (например, «CSS Nepal shared application round»).
    print("отдельные приёмы:")
    for name, count in sorted(Counter(a.name for a in admissions if a.kind != JOINT_KIND).items()):
        print(f"  {count:4}  {name}")
    duplicates = [slug for slug, count in Counter((row.university_oid, row.slug) for row in rows).items() if count > 1]
    print("повторы кодов:", duplicates)
    for row in rows[:5]:
        print("пример:", row)


def _selftest() -> None:
    assert slugify("Sähkö- ja automaatiotekniikka (AMK)") == "sahko-ja-automaatiotekniikka-amk"
    assert code({"koodiUri": "hakutapa_02#1"}) == "hakutapa_02" and code(None) == ""
    assert texts({"fi": " Kemia ", "sv": "", "en": None}) == {"fi": "Kemia"} and texts(None) == {}
    assert admission_year(date(2026, 12, 14)) == 2027 and admission_year(date(2027, 3, 1)) == 2027

    def toteutus(number: int, *languages: str, **extra: object) -> dict:
        return {
            "oid": f"1.2.17.{number:05}",
            "tila": "julkaistu",
            "nimi": {"en": "Nursing, full-time"},
            "tarjoajat": [{"paikkakunta": {"nimi": {"fi": "Oulu"}}}],
            "metadata": {
                "opetus": {
                    "opetuskieli": [{"koodiUri": f"oppilaitoksenopetuskieli_{language}#2"} for language in languages],
                    "suunniteltuKestoVuodet": 3,
                    "suunniteltuKestoKuukaudet": 6,
                    "maksut": [{"maksullisuustyyppi": "lukuvuosimaksu", "maksunMaara": 10000.0}],
                }
            },
            **extra,
        }

    def point(number: int, toteutus_number: int, haku: str, year: int = 2027, **extra: object) -> dict:
        return {
            "oid": f"1.2.20.{number}",
            "toteutusOid": f"1.2.17.{toteutus_number:05}",
            "tila": "julkaistu",
            "hakuOid": haku,
            "paateltyAlkamiskausi": {"vuosi": str(year), "kausiUri": "kausi_s#1"},
            "jarjestyspaikka": {"paikkakunta": {"nimi": {"fi": "Jyväskylä"}}},
            "pohjakoulutusvaatimus": [{"koodiUri": "pohjakoulutusvaatimuskouta_114#1"}],
            "metadata": {"aloituspaikat": {"lukumaara": 35}},
            **extra,
        }

    joint = {
        "oid": "joint",
        "nimi": {"en": "Joint application"},
        "hakutapa": {"koodiUri": "hakutapa_01"},
        "hakuajat": [{"alkaa": "2027-01-07T08:00", "paattyy": "2027-01-21T15:00"}],
    }
    rolling = {"oid": "rolling", "nimi": {"fi": "Jatkuva haku"}, "hakutapa": {"koodiUri": "hakutapa_04"}, "hakuajat": []}
    transfer = {**joint, "oid": "transfer", "kohdejoukonTarkenne": {"koodiUri": "haunkohdejoukontarkenne_1#1"}}
    nepal = {**joint, "oid": "nepal", "nimi": {"en": "CSS Nepal shared application round - fall 2026"}}
    koulutus = {
        "nimi": {"fi": "Sairaanhoitaja (AMK)", "en": "Bachelor of Health Care"},
        "metadata": {"tutkintonimike": [{"nimi": {"fi": "Sairaanhoitaja (AMK)"}}]},
        "haut": [joint, rolling, transfer, nepal],
        "toteutukset": [
            toteutus(1, "4"),  # два приёма — одна строка
            toteutus(2, "4", "1"),  # финский и английский — строка финская, оба языка запомнены
            toteutus(3, "1"),  # только перевод из другого вуза
            toteutus(4, "1"),  # приём прошлого года
            toteutus(5, "1"),  # приёма нет
            toteutus(6, "1", tila="arkistoitu"),
            toteutus(7, "1"),  # вуз в поиске не назван
            toteutus(8, "1"),  # учёба с января
            toteutus(9, "1"),  # только после открытого университета
            toteutus(10, "1"),  # только закрытый приём
            toteutus(11, "1"),  # только для имеющих степень
        ],
        "hakukohteet": [
            point(1, 1, "joint"),
            point(2, 1, "rolling", hakuajat=[{"alkaa": "2026-11-01T08:00", "paattyy": "2027-04-30T15:00"}]),
            point(3, 2, "joint"),
            point(4, 3, "transfer"),
            point(5, 4, "joint", year=2026),
            point(6, 7, "joint"),
            point(8, 8, "joint", paateltyAlkamiskausi={"vuosi": "2027", "kausiUri": "kausi_k#1"}),
            point(9, 9, "joint", pohjakoulutusvaatimus=[{"koodiUri": "pohjakoulutusvaatimuskouta_115#1"}]),
            point(7, 5, "joint", tila="tallennettu"),  # черновик приёма не считается
            point(10, 10, "nepal"),
            point(11, 11, "joint", pohjakoulutusvaatimus=[{"koodiUri": "pohjakoulutusvaatimuskouta_101#1"}, {"koodiUri": "pohjakoulutusvaatimuskouta_116#1"}]),
        ],
    }
    hit = {
        "oid": "k",
        "toteutukset": [
            {"toteutusOid": f"1.2.17.{n:05}", "oppilaitosOid": "1.2.10.5", "oppilaitosNimi": {"fi": "Savonia-ammattikorkeakoulu"}}
            for n in (1, 2, 3, 4, 5, 6, 9, 10, 11)
        ],
    }
    skipped: Counter = Counter()
    rows = rows_of(hit, check_programme(koulutus, "k"), "college", 2027, skipped)
    assert [row.slug for row in rows] == ["bachelor-of-health-care-1", "bachelor-of-health-care-2"], rows
    assert dict(skipped) == {
        "только перевод из другого вуза": 1,
        "учёба не с этой осени": 2,
        "только после учёбы в вузе": 2,
        "только закрытый приём": 1,
        "нет приёма": 1,
        "вариант не опубликован": 1,
        "вуз не назван в поиске": 1,
    }, skipped
    first, second = rows
    assert (first.language, first.city, first.duration_years, first.level) == ("en", "jyvaskyla", 3.5, "college")
    assert (first.fee_kind, first.fee_amount) == ("lukuvuosimaksu", 10000.0)
    assert first.source_url == "https://opintopolku.fi/konfo/en/toteutus/1.2.17.00001"
    # у каждого приёма свой срок; без своих дат — по расписанию приёма
    assert [admission.windows[0][1] for admission in first.admissions] == ["2027-01-21T15:00", "2027-04-30T15:00"]
    assert first.admissions[0].places == 35 and first.admissions[1].kind == "hakutapa_04"
    assert second.language == "fi" and second.all_languages == ["fi", "en"]

    assert is_transfer({"hakutapa": {"koodiUri": "hakutapa_05#1"}}) and not is_transfer(joint)
    assert for_school_leavers({}) and not for_school_leavers({"pohjakoulutusvaatimus": [{"koodiUri": "pohjakoulutusvaatimuskouta_xx#1"}]})

    # непонятный ответ — остановка, а не пустой каталог
    for broken in ([], {"nimi": {}}, {**koulutus, "haut": []}):
        try:
            rows_of(hit, check_programme(broken, "k"), "college", 2027, Counter())
        except CatalogueChanged:
            pass
        else:
            raise AssertionError("ожидалась ошибка CatalogueChanged")
    print("fi_opintopolku selftest: ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--limit", type=int, help="сколько программ прочитать")
    parser.add_argument("--only", help="OID одной программы")
    arguments = parser.parse_args()
    if arguments.selftest:
        _selftest()
    else:
        from dotenv import load_dotenv

        load_dotenv()
        report(collect(arguments.limit, arguments.only))
        print(polite.report_and_reset())
