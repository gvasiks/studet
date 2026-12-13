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


def _programmes() -> list[dict]:
    from db import fetch_all, get_service_client

    client = get_service_client()
    return fetch_all(
        lambda: client.table("programme")
        .select("id, slug, name_en, source_url, university!inner(slug)")
        .in_("university.slug", list(UNIVERSITIES))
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
