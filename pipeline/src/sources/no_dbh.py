"""Норвегия: каталог первой ступени из открытых данных HK-dir (DBH).

Источник — https://dbh.hkdir.no/api/Tabeller/, без ключа, лицензия NLOD:
источником обязательно называть DBH (документация интерфейса, «Bruksvilkår»).
Разведка — docs/checks/NO-PHASE0-SOURCES.md, план — docs/PLAN-NORWAY.md.

ШАГ 1 ПЛАНА: сборщик только читает и печатает сводку. В базу он не пишет, в
main.py не подключён.

Две таблицы:
- 370 Studieplasser — предложения приёма: вуз, название, число мест,
  прошлогодние проходные. Отдаётся только целиком (CSV, около 33 МБ);
- 347 Studieprogram — описание программы: уровень, объём, язык. Берётся
  запросом на один год (около 15 МБ).
Соединяются по коду вуза и коду программы.

Строка каталога — предложение общей подачи Samordna opptak (Opptakstype = N)
за последний год, который есть в таблице 370. Одна программа в трёх городах —
три строки: места и проходные у каждой свои.

Не берётся то, что не ведёт к диплому первой ступени: годичные курсы
(Årsstudium) и отдельные предметы.

Проходные:
- «0» в обеих квотах — приняли всех подходящих (all_admitted), но только если
  это же предложение было в таблице годом раньше. У предложений, которые
  набирают впервые, стоит 0 и там, где конкурс был: психология в Agder — 0 в
  таблице и 64,9 на странице вуза. У них проходной неизвестен (new_offer).
  Редко расходится и старое: вуз публикует июльское число, в таблице 0;
  Сверено со страницами вузов 2026-12-20, docs/PLAN-NORWAY.md;
- баллы больше 100 — шкала собственных испытаний вуза (AHO), с баллом общей
  подачи их сравнивать нельзя: own_scale.

Язык «en» в данных НЕ значит, что на программу берут без норвежского: так
помечены и программы, где английский — предмет изучения.

Город — из названия предложения или программы; если там его нет — из таблицы
no_cities.py, собранной по страницам вузов. Нет и там — поле пустое.

Запуск (из папки pipeline):
  python src/sources/no_dbh.py --selftest              # без сети
  python src/sources/no_dbh.py --t370 FILE --t347 FILE # с диска, без сети
  python src/sources/no_dbh.py                         # два запроса, ответы на диске неделю
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import polite
from no_cities import BY_OFFER, city_from_table

API = "https://dbh.hkdir.no/api/Tabeller"
CACHE_DIR = Path(__file__).resolve().parent.parent.parent / ".cache" / "no_dbh"
CACHE_DAYS = 7

# Меньше строк общей подачи за год — таблица ещё не заполнена или изменилась.
MIN_OFFERS = 1000

# Колонка Opptakstype в таблице двойная (код и название), поэтому читаем по
# номерам, а шапку сверяем целиком.
HEADER_370 = [
    "Institusjonskode", "Institusjonsnavn", "Avdelingskode", "Avdelingsnavn", "Årstall", "Semester", "Semesternavn",
    "Opptaksmodellkode", "Opptaksmodellnavn", "Studietypekode", "Studietype navn", "Utdanningsområde",
    "Studieprogramkode", "Studieprogramnavn", "Opptakstype", "Opptakstype", "Poenggrense primærkvote",
    "Poenggrense ordinær kvote", "Antall studieplasser", "Antall studieplasser Y-vei",
]
FIELDS_347 = {
    "Institusjonskode", "Årstall", "Semesternavn", "Studieprogramkode", "Nivånavn", "Studiepoeng", "Underv.språk",
    "Andel av heltid", "Organisering",
}

LEVELS = {
    "Bachelor, 3-årig": "bachelor",
    "Bachelor, 4-årig": "bachelor",
    "Master, 5-årig": "integrated",
    "Profesjonsstudium": "professional",  # медицина, право, психология
    "Høyskolekandidat, 2-årig": "short",
    "Høyskolekandidat, 3-årig": "short",
}
ONLINE = {"Rent nettbasert (ny)", "Nettbasert undervisning"}
NOT_A_DEGREE = {"Årsstudium, 60-studiepoeng", "Lavere nivå (øvrige)"}

# «se» — северносаамский язык, не страна.
LANGUAGES = {
    "NOR": "no", "NOB": "no", "NNO": "no", "ENG": "en", "SME": "se", "SMJ": "smj", "SMA": "sma", "FRE": "fr",
    "GER": "de", "SPA": "es", "ITA": "it", "JPN": "ja", "CHI": "zh", "RUS": "ru", "ARA": "ar",
}

# Города, которые встречаются в названиях. Кампусы с именем области (Vestfold,
# Hallingdal) сюда не входят: какой это город, таблица не говорит.
CITIES = {
    "Alta", "Arendal", "Bergen", "Bodø", "Bø", "Drammen", "Elverum", "Fredrikstad", "Førde", "Gjøvik", "Grimstad",
    "Halden", "Hamar", "Hammerfest", "Harstad", "Haugesund", "Hønefoss", "Kirkenes", "Kongsberg", "Kongsvinger", "Kristiansand",
    "Kristiansund", "Levanger", "Lillehammer", "Mo i Rana", "Molde", "Namsos", "Narvik", "Notodden", "Oslo",
    "Porsgrunn", "Rauland", "Rena", "Sandnes", "Sandvika", "Sandnessjøen", "Sogndal", "Stavanger", "Stavern", "Steinkjer",
    "Stjørdal", "Stord", "Tromsø", "Trondheim", "Tynset", "Volda", "Ålesund",
}


class CatalogueChanged(RuntimeError):
    """Ответ не похож на ожидаемый — формат изменился, записывать нечего."""


@dataclass
class LastYear:
    year: int
    seats: int
    first_diploma: float | None  # проходной в квоте первого аттестата
    ordinary: float | None  # проходной в обычной квоте
    all_admitted: bool
    new_offer: bool  # годом раньше не было: «0» ничего не значит
    own_scale: bool


@dataclass
class Row:
    slug: str
    university_no: str
    university: str
    department: str
    offer_code: str
    programme_code: str
    name: str  # название предложения: «Sykepleie, Molde»
    programme: str  # название программы: «Bachelor i sykepleie»
    level: str
    credits: float
    language: str
    cities: list[str]
    full_time: bool
    organisation: str
    spring_start: bool
    last_year: LastYear


def slugify(text: str) -> str:
    text = text.lower().replace("ø", "o").replace("æ", "ae").replace("å", "a")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def cities_of(*names: str) -> list[str]:
    """Города из первого названия, где они есть: «Medisin, Trondheim/Ålesund» -> два."""
    for name in names:
        found = [part.strip() for part in re.split(r"[,/]", name) if part.strip() in CITIES]
        if found:
            return [slugify(city) for city in dict.fromkeys(found)]
    return []


def number(text: str) -> float | None:
    return float(text) if text else None


def limits_of(first: str, ordinary: str, seats: str, year: int, new_offer: bool = False) -> LastYear:
    values = (number(first), number(ordinary))
    return LastYear(
        year=year,
        seats=int(float(seats or 0)),
        first_diploma=values[0] or None,
        ordinary=values[1] or None,
        all_admitted=values == (0, 0) and not new_offer,
        new_offer=new_offer,
        own_scale=any(value is not None and value > 100 for value in values),
    )


def offers_of(text: str) -> tuple[int, list[list[str]], set[tuple[str, str]]]:
    """Таблица 370: строки общей подачи за последний заполненный год и коды
    предложений (вуз, предложение) предыдущего года."""
    reader = csv.reader(io.StringIO(text.lstrip("\ufeff")))
    if next(reader, None) != HEADER_370:
        raise CatalogueChanged("таблица 370: другая шапка")
    years: dict[int, list[list[str]]] = {}
    for line in reader:
        if len(line) != len(HEADER_370):
            raise CatalogueChanged("таблица 370: в строке другое число колонок")
        line = [cell.strip() for cell in line]
        if line[14] == "N":
            years.setdefault(int(line[4]), []).append(line)
    full = [year for year, lines in years.items() if len(lines) >= MIN_OFFERS]
    if not full:
        raise CatalogueChanged(f"таблица 370: нет года, где предложений общей подачи хотя бы {MIN_OFFERS}")
    year = max(full)
    return year, years[year], {(line[0], line[9]) for line in years.get(year - 1, [])}


def programmes_of(data: object, year: int) -> dict[tuple[str, str], dict]:
    """Таблица 347: описание по коду вуза и программы; осень важнее весны."""
    if not isinstance(data, list) or not data or not FIELDS_347 <= set(data[0]):
        raise CatalogueChanged("таблица 347: ответ не похож на список программ")
    result: dict[tuple[str, str], dict] = {}
    for record in data:
        if record["Årstall"] != str(year):
            raise CatalogueChanged(f"таблица 347: пришёл {record['Årstall']} год вместо {year}")
        key = (record["Institusjonskode"].strip(), record["Studieprogramkode"].strip())
        if key not in result or record["Semesternavn"] == "Høst":
            result[key] = record
    return result


def rows_of(
    offers: list[list[str]], programmes: dict[tuple[str, str], dict], year: int, skipped: Counter,
    previous: set[tuple[str, str]],
) -> list[Row]:
    rows = []
    for line in offers:
        programme = programmes.get((line[0], line[12]))
        if programme is None:
            skipped["нет описания в таблице 347"] += 1
            continue
        level_name = programme["Nivånavn"]
        if level_name in NOT_A_DEGREE:
            skipped[level_name] += 1
            continue
        if level_name not in LEVELS:
            raise CatalogueChanged(f"незнакомый уровень «{level_name}»")
        language = programme["Underv.språk"]
        name = re.sub(r"\s+,", ",", line[10])
        rows.append(
            Row(
                slug=f"{slugify(name)[:60].strip('-')}-{int(line[0])}-{line[9]}",
                university_no=line[0],
                university=line[1],
                department=line[3],
                offer_code=line[9],
                programme_code=line[12],
                name=name,
                programme=line[13],
                level=LEVELS[level_name],
                credits=float(programme["Studiepoeng"]),
                language=LANGUAGES.get(language, language.lower()),
                cities=(
                    cities_of(name, line[13])
                    or city_from_table(line[0], name, programme["Organisering"] in ONLINE)
                    # NLA называет город в отделении: «Avdeling for pedagogikk - Bergen»
                    or cities_of(line[3].rsplit(" - ", 1)[-1])
                ),
                full_time=float(programme["Andel av heltid"]) == 1,
                organisation=programme["Organisering"],
                spring_start=any(part.strip() == "vår" for part in name.split(",")),
                last_year=limits_of(line[16], line[17], line[18], year, new_offer=(line[0], line[9]) not in previous),
            )
        )
    return rows


def _download(url: str, query: dict | None) -> bytes:
    """Таблица 347 отдаётся только на POST, а polite.open_url умеет лишь GET.
    Правила те же: robots.txt, пауза и наш User-Agent — из polite."""
    if query is None:
        with polite.open_url(url, timeout=300) as response:
            return response.read()
    polite._wait_turn(url)
    request = urllib.request.Request(
        url,
        data=json.dumps(query, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": polite.user_agent()},
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        return response.read()


def fetch(name: str, url: str, query: dict | None = None, fresh: bool = False) -> str:
    cached = CACHE_DIR / name
    if not fresh and cached.exists() and time.time() - cached.stat().st_mtime < CACHE_DAYS * 24 * 3600:
        return cached.read_text(encoding="utf-8")
    try:
        body = _download(url, query)
    except urllib.error.HTTPError as error:
        raise CatalogueChanged(f"{name}: сервер ответил {error.code}") from None
    except (urllib.error.URLError, TimeoutError) as error:
        raise CatalogueChanged(f"{name}: нет связи ({type(error).__name__})") from None
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(body)
    return body.decode("utf-8")


def programmes_query(year: int) -> dict:
    return {
        "tabell_id": 347, "api_versjon": 1, "statuslinje": "N", "kodetekst": "J", "desimal_separator": ".",
        "variabler": ["*"], "sortBy": [],
        "filter": [{"variabel": "Årstall", "selection": {"filter": "item", "values": [str(year)]}}],
    }


def collect(fresh: bool = False, t370: str | None = None, t347: str | None = None) -> list[Row]:
    if t370 and t347:
        year, offers, previous = offers_of(Path(t370).read_text(encoding="utf-8"))
        described = Path(t347).read_text(encoding="utf-8")
    else:
        year, offers, previous = offers_of(fetch("370.csv", f"{API}/bulk-csv?rptNr=370", fresh=fresh))
        described = fetch(f"347-{year}.json", f"{API}/hentJSONTabellData", programmes_query(year), fresh)
    programmes = programmes_of(json.loads(described), year)
    skipped: Counter = Counter()
    rows = rows_of(offers, programmes, year, skipped, previous)
    print(f"no_dbh: год {year}, предложений общей подачи {len(offers)}, описаний программ {len(programmes)}")
    print("no_dbh: не взято — " + ", ".join(f"{reason}: {count}" for reason, count in skipped.most_common()))
    return rows


def report(rows: list[Row]) -> None:
    print(f"\nстрок каталога: {len(rows)} | вузов: {len({row.university_no for row in rows})}"
          f" | программ: {len({(row.university_no, row.programme_code) for row in rows})}"
          f" | мест: {sum(row.last_year.seats for row in rows)}")
    for label, values in (
        ("вуз", [row.university for row in rows]),
        ("уровень", [row.level for row in rows]),
        ("язык", [row.language for row in rows]),
        ("очно полный день", [row.full_time for row in rows]),
        ("форма", [row.organisation for row in rows]),
        ("старт весной", [row.spring_start for row in rows]),
        ("проходной", [
            "своя шкала" if row.last_year.own_scale else "приняли всех" if row.last_year.all_admitted
            else "число" if row.last_year.ordinary else "новое, неизвестно" if row.last_year.new_offer
            else "пусто" for row in rows
        ]),
        ("город", [", ".join(row.cities) or None for row in rows]),
    ):
        print(f"{label}: {Counter(values).most_common(30)}")
    without_city = Counter(row.university for row in rows if not row.cities)
    print(f"без города, по вузам ({sum(without_city.values())}): {without_city.most_common()}")
    names = {(row.university_no, row.name) for row in rows}
    unused = [f"{number} {name}" for number, name in BY_OFFER if (number, name) not in names]
    print(f"строк no_cities.py, которых нет в каталоге ({len(unused)}): {unused[:20]}")
    print(f"на английском: {[f'{row.university_no} {row.name}' for row in rows if row.language == 'en']}")
    slugs = Counter(row.slug for row in rows)
    print(f"повторы адресов: {[slug for slug, count in slugs.items() if count > 1][:10]}")
    for row in rows[:2]:
        print("пример:", row)


def _selftest() -> None:
    assert slugify("Økonomi og språk") == "okonomi-og-sprak"
    assert cities_of("Medisin, Trondheim/Ålesund", "Medisinstudiet") == ["trondheim", "alesund"]
    assert cities_of("Friluftsliv", "Friluftsliv, bachelorstudium, Sogndal") == ["sogndal"]
    assert cities_of("Sykepleie, deltid, Hallingdal") == [] and cities_of("Bergensk kultur") == []

    assert city_from_table("1110", "Biologi", online=False) == ["oslo"]
    assert city_from_table("1110", "Biologi", online=True) == []
    assert city_from_table("1130", "Nautikk", online=False) == ["tromso"]
    assert city_from_table("1130", "Nytt studium", online=False) == []
    assert city_from_table("1160", "Sykepleie, distriktsvennlig i Ryfylke", online=False) == []

    full = limits_of("25.20", "31.90", "110", 2026)
    assert (full.first_diploma, full.ordinary, full.seats, full.all_admitted, full.own_scale) == (25.2, 31.9, 110, False, False)
    assert limits_of("0.00", "0.00", "20", 2026) == LastYear(2026, 20, None, None, True, False, False)
    assert limits_of("0.00", "0.00", "45", 2026, new_offer=True) == LastYear(2026, 45, None, None, False, True, False)
    assert limits_of("", "52.30", "24", 2026) == LastYear(2026, 24, None, 52.3, False, False, False)
    assert not limits_of("", "", "30", 2026).all_admitted and limits_of("131.90", "142.97", "60", 2026).own_scale

    def offer(code: str, name: str, programme: str, year: str = "2026", kind: str = "N") -> list[str]:
        return ["0232", "Høgskolen i Molde", "1", "Avdeling", year, "3", "Høst", "NOM", "NOM", f"{code}   ", name,
                "X", f"{programme}  ", f"Studium {programme}", kind, "Samordna opptak", "0.00", "0.00", "20", ""]

    def table(lines: list[list[str]], header: list[str] = HEADER_370) -> str:
        output = io.StringIO()
        csv.writer(output).writerows([header, *lines])
        return "\ufeff" + output.getvalue()

    def described(programme: str, level: str = "Bachelor, 3-årig", language: str = "NOR", **extra: str) -> dict:
        record = {"Institusjonskode": "0232", "Årstall": "2026", "Semesternavn": "Høst", "Studieprogramkode": programme,
                  "Nivånavn": level, "Studiepoeng": "180.00", "Underv.språk": language, "Andel av heltid": "1.00",
                  "Organisering": "Undervisning ved studiested (ny)"}
        record.update(extra)
        return record

    # последний заполненный год: у 2027 одна строка — он ещё не готов
    many = [offer(str(n), "Sykepleie, Molde", "40") for n in range(MIN_OFFERS)]
    year, offers, previous = offers_of(table([
        *many, offer("1", "IT", "21", year="2027"), offer("2", "IT", "21", kind="L"), offer("7", "IT", "21", year="2025"),
    ]))
    assert previous == {("0232", "7")}
    assert year == 2026 and len(offers) == MIN_OFFERS and offers[0][12] == "40"

    skipped: Counter = Counter()
    rows = rows_of(
        [[cell.strip() for cell in line] for line in (
            offer("50", "Sykepleie , Molde", "40"), offer("51", "Medisin, vår", "41"),
            offer("52", "Engelsk", "42"), offer("53", "IT", "43"),
        )],
        programmes_of([
            described("40", Semesternavn="Vår", **{"Underv.språk": "ENG"}), described("40"),
            described("41", level="Profesjonsstudium"), described("42", level="Årsstudium, 60-studiepoeng"),
        ], 2026),
        2026, skipped, {("0232", "50")},
    )
    assert [row.last_year.all_admitted for row in rows] == [True, False]
    assert [(row.name, row.level, row.language, row.spring_start) for row in rows] == [
        ("Sykepleie, Molde", "bachelor", "no", False), ("Medisin, vår", "professional", "no", True),
    ], rows
    assert rows[0].slug == "sykepleie-molde-232-50" and rows[0].cities == ["molde"]
    assert dict(skipped) == {"Årsstudium, 60-studiepoeng": 1, "нет описания в таблице 347": 1}, skipped

    # непонятный ответ — остановка, а не пустой каталог
    for broken in (
        lambda: offers_of(table(many, ["Kode"])),
        lambda: offers_of(table(many[:5])),
        lambda: programmes_of([], 2026),
        lambda: programmes_of([{"title": "Valideringsfeil"}], 2026),
        lambda: programmes_of([described("40")], 2027),
        lambda: rows_of(offers[:1], {("0232", "40"): described("40", level="Doktorgrad")}, 2026, Counter(), set()),
    ):
        try:
            broken()
        except CatalogueChanged:
            pass
        else:
            raise AssertionError("ожидалась ошибка CatalogueChanged")
    print("no_dbh selftest: ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--fresh", action="store_true", help="не брать ответы с диска")
    parser.add_argument("--t370", help="файл CSV таблицы 370 (без сети)")
    parser.add_argument("--t347", help="файл JSON таблицы 347 (без сети)")
    arguments = parser.parse_args()
    if arguments.selftest:
        _selftest()
        sys.exit(0)
    from dotenv import load_dotenv

    load_dotenv()
    report(collect(arguments.fresh, arguments.t370, arguments.t347))
    print(polite.report_and_reset())
