"""Латышские названия программ, которые преподаются на латышском.

Сборщики ЛУ, RSU, DU и других читают английский раздел сайта вуза, поэтому у
программы есть только name_en: на латышской странице стояло «Pharmacy», а
искать её будут словом «Farmācija» (найдено 2026-12-13, 282 программы).

Название не переводится. Вуз сам связывает английскую страницу программы с
латышской ссылкой <link rel="alternate" hreflang="lv">; скрипт открывает
латышскую страницу и берёт её заголовок h1. Нет ссылки, нет h1, заголовок
совпал с английским или одна латышская страница досталась программам с разными
английскими названиями — строка в отчёт, в базу ничего.

Пишется только пустое name_lv. Сбор каталога его не стирает: main.py не
трогает поля, которых сборщик не нашёл (catalog_diff.fill_missing_keys).
Robots.txt и паузы — polite.open_url, как у сборщиков.

  python src/fill_latvian_names.py --selftest
  python src/fill_latvian_names.py                        # прочитать и показать
  python src/fill_latvian_names.py --save names.json      # и сохранить
  python src/fill_latvian_names.py --load names.json --apply   # записать сохранённое
  python src/fill_latvian_names.py --niid                 # названия из таблицы NIID_NAMES (ниже)
  python src/fill_latvian_names.py --niid --apply         # и записать их
"""

from __future__ import annotations

import html
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin, urlparse

# Вузы, у которых hreflang ведёт на страницу той же программы (проверено
# 2026-12-13). JVLMA ставит туда главную страницу, у EKA и LKA ссылки нет.
UNIVERSITIES = ("lu", "rsu", "du", "riseba", "bsa", "rnu")

# Названия из государственной базы NIID.lv (снимок 2026-12-14) для вузов, у которых
# нет ссылки на латышскую страницу (EKA, LKA, JVLMA, LMA, TSI, Turība).
# Сопоставлено вручную по английскому названию и уровню; в NIID каждому
# соответствует одна запись. Пометка «(uzņemšana 2026./27. gadā)» убрана.
# вуз -> слаг программы -> (номер записи NIID, название)
NIID_NAMES: dict[str, dict[str, tuple[str, str]]] = {
    "eka": {
        "accounting-and-finance-management": ("28241", "Grāmatvedība un finanšu vadība"),
        "business-economics-lv": ("24973", "Biznesa ekonomika"),
        "computer-game-design": ("28059", "Datorspēļu dizains"),
        "culture-management": ("106", "Kultūras vadība"),
        "information-technologies-programming-lv": ("20860", "Informācijas tehnoloģijas"),
        "interior-design": ("107", "Interjera dizains"),
        "law": ("24974", "Tiesību zinātne"),
        "management-lv": ("2074", "Vadības zinības"),
        "marketing-lv": ("26595", "Mārketings"),
        "international-trade-and-logistics": ("16402", "Starptautiskie tirdzniecības darījumi un loģistika"),
        "brand-design": ("26593", "Zīmola dizains"),
        "business-administration-lv": ("4348", "Biznesa vadība"),
        "circular-economy-and-social-entrepreneurship-lv": ("26592", "Aprites ekonomika un sociālā uzņēmējdarbība"),
        "international-cultural-project-management-lv": ("26594", "Starptautisko kultūras projektu vadība"),
    },
    "jvlma": {
        "music-theatre-arts-dance-visual-arts-teacher-bachelor": ("533", "Mūzikas, teātra mākslas, dejas, vizuālās mākslas skolotājs"),
        "music-dance-arts-vocationally-oriented-and-interest-related-education-teacher-college": ("25744", "Mūzikas, dejas un mākslas profesionālās ievirzes un interešu izglītības skolotājs"),
        "arts-doctoral": ("26079", "Mākslas (Mūzika un skatuves māksla)"),
        "musicology-doctoral": ("119", "Muzikoloģija"),
        "musicology-master": ("120", "Muzikoloģija"),
    },
    "lka": {
        "audiovisual-art": ("194", "Audiovizuālā māksla"),
        "contemporary-dance": ("201", "Laikmetīgās dejas māksla"),
        "creative-industries": ("24464", "Radošās industrijas"),
        "culture-and-arts-studies": ("24530", "Kultūras un mākslu studijas"),
        "drama-and-text-studies": ("197", "Drāmas un teksta studijas"),
        "intercultural-relations": ("18397", "Starpkultūru sakari"),
        "sociology-and-management-of-culture": ("196", "Kultūras socioloģija un menedžments"),
        "stage-acting": ("198", "Dramatiskā teātra aktiera māksla"),
        "theatre-directing": ("199", "Dramatiskā teātra režijas māksla"),
        "academic-doctoral-study-programme-arts": ("204", "Mākslas"),
        "professional-doctoral-study-programme-in-arts-arts-sub-programme-audiovisual-arts-theatre-and-contemporary-dance-lv": ("26080", "Mākslas - Audiovizuālā māksla, teātris un laikmetīgā deja"),
        "audiovisual-and-performing-art": ("24944", "Audiovizuālā un skatuves māksla"),
        "creative-industries-and-growth-management": ("25733", "Radošās industrijas un izaugsmes menedžments"),
        "cultural-and-arts-management": ("172", "Kultūras un mākslas pārvaldība"),
        "cultural-heritage-governance-and-communication": ("25732", "Kultūras mantojuma pārvaldība un komunikācija"),
    },
    "lma": {
        "art-history-and-theory-1-bachelor": ("272", "Mākslas vēsture un teorija"),
        "ceramics-bachelor": ("24223", "Keramika"),
        "environmental-art-bachelor": ("24226", "Vides māksla"),
        "fashion-design-bachelor": ("24227", "Modes dizains"),
        "glass-art-bachelor": ("24224", "Stikla māksla"),
        "graphic-art-bachelor": ("24221", "Grafika"),
        "graphic-design-bachelor": ("270", "Grafikas dizains"),
        "interior-design-bachelor": ("26849", "Interjera dizains"),
        "metal-design-bachelor": ("24225", "Metāla dizains"),
        "motion-image-sound-bachelor": ("24229", "Kustība. Attēls. Skaņa"),
        "painting-bachelor": ("137", "Glezniecība"),
        "product-design--bachelor": ("26850", "Produktu dizains"),
        "restoration-bachelor": ("24230", "Restaurācija"),
        "sculpture-bachelor": ("266", "Tēlniecība"),
        "stage-design-bachelor": ("24228", "Scenogrāfija"),
        "textile-art-bachelor": ("24222", "Tekstils"),
        "visual-communication-bachelor": ("271", "Vizuālā komunikācija"),
        "art-history-and-theory-1-master": ("2105", "Mākslas vēsture un teorija"),
        "ceramics-master": ("24233", "Keramika"),
        "drawing-master": ("26847", "Zīmēšana"),
        "environmental-art-master": ("24236", "Vides māksla"),
        "fashion-design-master": ("24237", "Modes dizains"),
        "functional-design--master": ("2103", "Funkcionālais dizains"),
        "glass-art-master": ("24234", "Stikla māksla"),
        "graphic-art-master": ("24231", "Grafika"),
        "metal-design-master": ("24235", "Metāla dizains"),
        "painting-master": ("2101", "Glezniecība"),
        "sculpture-master": ("2102", "Tēlniecība"),
        "stage-design-master": ("2104", "Scenogrāfija"),
        "textile-art-master": ("24232", "Tekstils"),
        "visual-communication-master": ("24238", "Vizuālā komunikācija"),
    },
    "rsu": {
        "health-psychology": ("18521", "Veselības psiholoģija"),
    },
    "tsi": {
        "aviation-transport-lv": ("16405", "Avioinženierija"),
        "business-and-management-bachelor-lv": ("573", "Uzņēmējdarbība un vadība"),
        "computer-engineering-lv": ("571", "Datorinženierija un elektronika"),
        "computer-science-cybersecurity-lv": ("28639", "Datorzinātnes: kiberdrošība"),
        "computer-sciences-lv": ("572", "Datorzinātnes: programmatūras inženierija"),
        "robotics-lv": ("25237", "Robotika"),
        "transport-and-business-logistics-lv": ("581", "Transports un loģistika"),
        "digital-economy-and-business-lv": ("26819", "Digitālā ekonomika un uzņēmējdarbība"),
        "telematics-and-logistics-lv": ("575", "Telemātika un loģistika"),
        "business-and-management-lv": ("578", "Uzņēmējdarbība un vadība"),
        "computer-engineering-and-electronics-lv": ("28598", "Viedās elektroniskās sistēmas un robotika"),
        "computer-sciences-master-lv": ("577", "Datorzinātnes: programmatūras inženierija"),
        "management-of-information-systems-lv": ("6531", "Informācijas sistēmu vadība"),
        "transport-and-logistics-lv": ("17576", "Intelektisks transports un viedā loģistika"),
    },
    "turiba": {
        "information-technology-lv": ("28330", "Informācijas tehnoloģijas"),
    },
}

# Три программы, которых нет в таблице выше, но название известно точно:
# у двух магистратур LMA одна страница с бакалавриатом (его название — в NIID),
# у психологии RSU название стоит на латышской странице вуза, а «Health
# Psychology» — прежняя программа, которую вуз перенаправил на ту же страницу.
OTHER_NAMES: dict[str, dict[str, str]] = {
    "lma": {"motion-image-sound-master": "Kustība. Attēls. Skaņa", "restoration-master": "Restaurācija"},
    "rsu": {"psychology-masters": "Psiholoģija"},
}

_LINK = re.compile(r"<link\b[^>]*>", re.I)
_H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.I | re.S)
# Пометка языка потока в заголовке ЛУ: «Biznesa procesu vadība (LV)», бывает и
# в середине: «Klīniskā optometrija (LV) (2 gadi)».
_STREAM = re.compile(r"\s*\((?:LV|EN|latviešu valodā)\)", re.I)


def latvian_url(page_html: str, page_url: str) -> str | None:
    """Адрес латышской версии страницы; None — вуз её не назвал или назвал главную."""
    for tag in _LINK.findall(page_html):
        if not re.search(r'hreflang="lv(?:-LV)?"', tag, re.I):
            continue
        href = re.search(r'href="([^"]+)"', tag)
        if not href:
            return None
        url = urljoin(page_url, html.unescape(href.group(1)))
        return url if urlparse(url).path.strip("/") not in ("", "lv") else None
    return None


def heading(page_html: str) -> str | None:
    """Текст первого непустого h1 без разметки и пометки языка."""
    for raw in _H1.findall(page_html):
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw))).strip()
        text = _STREAM.sub("", text)
        if text:
            return text
    return None


def settle(rows: list[dict]) -> tuple[list[dict], list[str]]:
    """Что можно записать и что отложено с причиной.

    rows: university, slug, name_en, url_lv, name_lv."""
    english_by_url: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        if row["url_lv"]:
            english_by_url[row["url_lv"]].add(_STREAM.sub("", row["name_en"] or "").lower())
    good, problems = [], []
    for row in rows:
        label = f"{row['university']}/{row['slug']} ({row['name_en']})"
        if not row["url_lv"]:
            problems.append(f"{label}: нет ссылки на латышскую страницу")
        elif not row["name_lv"]:
            problems.append(f"{label}: на {row['url_lv']} нет заголовка")
        elif row["name_lv"].lower() == (row["name_en"] or "").lower():
            problems.append(f"{label}: заголовок латышской страницы английский")
        elif len(english_by_url[row["url_lv"]]) > 1:
            problems.append(f"{label}: {row['url_lv']} стоит у программ с разными названиями")
        else:
            good.append(row)
    return good, problems


def collect() -> list[dict]:
    from polite import open_url

    cache: dict[str, str | None] = {}

    def page(url: str) -> str | None:
        if url not in cache:
            try:
                cache[url] = open_url(url, timeout=40).read().decode("utf-8", "replace")
            except Exception as error:  # одна страница не должна сорвать прогон
                print(f"  не открылась: {url} — {str(error)[:100]}")
                cache[url] = None
        return cache[url]

    rows = []
    for programme in _programmes():
        source = page(programme["source_url"])
        url_lv = latvian_url(source, programme["source_url"]) if source else None
        translated = page(url_lv) if url_lv else None
        rows.append(
            {
                "university": programme["university"]["slug"],
                "id": programme["id"],
                "slug": programme["slug"],
                "name_en": programme["name_en"],
                "url_lv": url_lv,
                "name_lv": heading(translated) if translated else None,
            }
        )
    return rows


def from_niid() -> tuple[list[dict], list[str]]:
    """Строки для записи из NIID_NAMES и программы, которых в таблице нет."""
    rows, missing = [], []
    for programme in _programmes(tuple(NIID_NAMES)):
        university, slug = programme["university"]["slug"], programme["slug"]
        entry = NIID_NAMES[university].get(slug)
        name = entry[1] if entry else OTHER_NAMES.get(university, {}).get(slug)
        if name:
            rows.append({**programme, "university": university, "name_lv": name})
        else:
            missing.append(f"{university}/{slug} ({programme['name_en']}): нет в таблице NIID_NAMES")
    return rows, missing


def _programmes(universities: tuple[str, ...] = UNIVERSITIES) -> list[dict]:
    from db import fetch_all, get_service_client

    client = get_service_client()
    return fetch_all(
        lambda: client.table("programme")
        .select("id, slug, name_en, source_url, university!inner(slug)")
        .in_("university.slug", list(universities))
        .eq("language_of_instruction", "lv")
        .is_("name_lv", "null")
        .order("id")
    )


def apply(rows: list[dict]) -> int:
    from db import get_service_client
    from db_retry import execute

    client = get_service_client()
    written = 0
    for row in rows:
        # is null в условии: то, что успели вписать руками, не перезаписывается
        result = execute(
            client.table("programme").update({"name_lv": row["name_lv"]}).eq("id", row["id"]).is_("name_lv", "null")
        )
        written += len(result.data)
    return written


def _selftest() -> None:
    page = '<link rel="alternate" hreflang="en" href="/en/x/"/><link rel="alternate" href="/studijas/farmacija/" hreflang="lv" />'
    assert latvian_url(page, "https://www.lu.lv/en/x/") == "https://www.lu.lv/studijas/farmacija/"
    assert latvian_url('<link href="https://b.lv/lv/a.html" rel="alternate" hreflang="lv-LV">', "https://b.lv") == "https://b.lv/lv/a.html"
    assert latvian_url('<link rel="alternate" hreflang="lv" href="/lv" />', "https://j.lv/en/a") is None, "главная — не программа"
    assert latvian_url("<p>нет</p>", "https://j.lv") is None
    assert heading("<h1> </h1><h1 class='a'><span>Biznesa procesu\n vadība</span> (LV)</h1>") == "Biznesa procesu vadība"
    assert heading("<h1>Klīniskā optometrija (LV) (2 gadi)</h1>") == "Klīniskā optometrija (2 gadi)"
    assert heading("<h2>x</h2>") is None
    base = {"university": "lu", "slug": "a", "id": "1"}
    good, problems = settle(
        [
            {**base, "name_en": "Pharmacy", "url_lv": "u1", "name_lv": "Farmācija"},
            {**base, "name_en": "Law", "url_lv": "u2", "name_lv": "Law"},
            {**base, "name_en": "A", "url_lv": "u3", "name_lv": "Viss"},
            {**base, "name_en": "B", "url_lv": "u3", "name_lv": "Viss"},
            {**base, "name_en": "C", "url_lv": None, "name_lv": None},
        ]
    )
    assert [row["name_lv"] for row in good] == ["Farmācija"] and len(problems) == 4
    for university, names in NIID_NAMES.items():
        ids = [niid_id for niid_id, _ in names.values()]
        assert len(ids) == len(set(ids)), f"{university}: одна запись NIID у двух программ"
        for slug, (niid_id, name) in names.items():
            assert niid_id.isdigit() and name and "uzņemšana" not in name.lower(), (university, slug)
    print("selftest ok")


def main() -> None:
    args = sys.argv[1:]
    if "--selftest" in args:
        _selftest()
        return
    from dotenv import load_dotenv

    load_dotenv()

    def option(name: str) -> str | None:
        return args[args.index(name) + 1] if name in args else None

    if "--niid" in args:
        good, problems = from_niid()
    else:
        loaded = option("--load")
        rows = json.loads(Path(loaded).read_text(encoding="utf-8")) if loaded else collect()
        if path := option("--save"):
            Path(path).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        good, problems = settle(rows)
    for row in sorted(good, key=lambda r: (r["university"], r["name_en"] or "")):
        print(f"{row['university']:7} {row['name_en']} → {row['name_lv']}")
    print(f"\nможно записать: {len(good)}; отложено: {len(problems)}")
    for line in problems:
        print("  " + line)
    if "--apply" in args:
        print(f"записано: {apply(good)}")
    else:
        print("записи не было (добавьте --apply)")


if __name__ == "__main__":
    main()
