"""Открываются ли ссылки на источники у подтверждённых фактов.

У каждого факта на сайте стоит ссылка «источник» (правило 5 CLAUDE.md). Вузы
удаляют и переносят страницы: 2026-12-22 нашёлся удалённый PDF правил RSU, на
который ссылались 42 факта, — на карточках стояла ссылка в никуда. Скрипт
берёт адреса из снимка подтверждений (docs/backups/verified-facts.json) и
открывает каждый по правилам polite.py; в базу ничего не пишет. Что делать с
мёртвой ссылкой, решает человек: сам факт мог и не измениться.

Заодно проверяются ссылки из текстов сайта (src/: словарь, права, гиды для
иностранцев), а у актов likumi.lv — действует ли акт: сайт показывает и
отменённые (на такой одно время опирался гид по ВНЖ).

Около 260 адресов. Дольше всех apply.lu.lv: 46 страниц с паузой 15 секунд, которую
требует его robots.txt, — весь прогон около 12 минут, запускать в фоне.

  python src/check_source_links.py --selftest
  python src/check_source_links.py
  python src/check_source_links.py --site   # только ссылки из текстов сайта, до минуты
"""

from __future__ import annotations

import json
import re
import sys
import urllib.error
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlparse

SNAPSHOT = Path(__file__).resolve().parents[2] / "docs" / "backups" / "verified-facts.json"
SITE = Path(__file__).resolve().parents[2] / "src"

# Сайты, которые закрываются от автоматических посетителей: ссылки на них
# открывает владелец.
BY_HAND = ("turiba.lv", "tsi.lv", "lma.lv", "lka.edu.lv", "malnavaskoledza.lv", "rgsl.edu.lv",
           "vienotauznemsana.lv", "va.lv", "vid.gov.lv", "e-seimas.lrs.lt", "vdai.lrv.lt")
# Адреса в коде, которые открывать незачем: свой сайт, словарь разметки, приём счётчика.
NOT_LINKS = ("studypick.eu", "schema.org", "eu.i.posthog.com")


def cited_urls(snapshot: dict) -> dict[str, Counter]:
    """Адрес источника -> сколько фактов какого вида на него ссылается."""
    found: dict[str, Counter] = defaultdict(Counter)

    def walk(kind: str, node: object) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key.endswith("url") and isinstance(value, str) and value.startswith("http"):
                    found[value][kind] += 1
                else:
                    walk(kind, value)
        elif isinstance(node, list):
            for item in node:
                walk(kind, item)

    for kind, rows in snapshot.items():
        walk(kind, rows)
    return found


def urls_in(text: str) -> set[str]:
    """Адреса, записанные в тексте файла."""
    found = {url.rstrip(".,;") for url in re.findall(r"https?://[^\s\"'`<>«»\\)]+", text)}
    return {url for url in found if urlparse(url).netloc not in NOT_LINKS}


def site_urls() -> dict[str, Counter]:
    found: dict[str, Counter] = defaultdict(Counter)
    for path in SITE.rglob("*"):
        if path.suffix in (".ts", ".tsx", ".json") and ".test." not in path.name:
            for url in urls_in(path.read_text(encoding="utf-8")):
                found[url][path.name] += 1
    return found


def in_force(page: str) -> bool:
    """Страница акта на likumi.lv говорит, что он действует."""
    return bool(re.search(r"Statuss:\s*Spēkā esošs", re.sub(r"<[^>]+>|\s+", " ", page).replace("  ", " ")))


def by_hand(url: str) -> bool:
    host = urlparse(url).netloc
    return any(host == site or host.endswith("." + site) for site in BY_HAND)


def _status(url: str) -> int | str:
    import polite

    try:
        with polite.open_url(quote(url, safe=":/?&=%#+,;@!()*'$~[]"), timeout=20) as response:
            if urlparse(url).netloc.endswith("likumi.lv"):
                if not in_force(response.read().decode("utf-8", "replace")):
                    return "акт не отмечен как действующий"
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except Exception as error:  # noqa: BLE001 — один сайт не мешает остальным
        return f"{type(error).__name__}: {str(error)[:80]}"


def main(site_only: bool = False) -> None:
    from dotenv import load_dotenv

    load_dotenv()
    cited = site_urls()
    if not site_only:
        for url, kinds in cited_urls(json.loads(SNAPSHOT.read_text(encoding="utf-8"))).items():
            cited[url].update(kinds)
    hosts: dict[str, list[str]] = defaultdict(list)
    for url in cited:
        if not by_hand(url):
            hosts[urlparse(url).netloc].append(url)

    # разные сайты — одновременно, один сайт — по очереди и с паузой (polite)
    def check_host(host: str) -> list[tuple[str, int | str]]:
        return [(url, _status(url)) for url in hosts[host]]

    with ThreadPoolExecutor(12) as pool:
        results = [pair for pairs in pool.map(check_host, hosts) for pair in pairs]
    broken = [(url, status) for url, status in results if status not in (200, 429)]
    busy = [url for url, status in results if status == 429]
    print(f"Адресов источников {len(cited)}, проверено {len(results)}, не открылось {len(broken)}")
    for url, status in broken:
        print(f"  {status}: {url} — {dict(cited[url])}")
    if busy:
        print(f"Сайт просит подождать ({len(busy)}) — это не поломка, повторить через несколько часов:")
        for url in busy:
            print(f"  {url}")
    skipped = [url for url in cited if by_hand(url)]
    if skipped:
        print(f"Открыть глазами ({len(skipped)}):")
        for url in skipped:
            print(f"  {url}")


def _selftest() -> None:
    snapshot = {"formulas": [{"source_url": "https://a.lv/x", "terms": [{"n": 1}]}, {"source_url": "https://a.lv/x"}],
                "rounds": [{"source_url": None, "nested": {"apply_url": "https://va.lv/y"}}]}
    assert cited_urls(snapshot) == {"https://a.lv/x": Counter(formulas=2), "https://va.lv/y": Counter(rounds=1)}
    assert by_hand("https://www.va.lv/y") and not by_hand("https://jvlma.lv/y"), "va.lv — не окончание jvlma.lv"
    assert urls_in('a: "https://a.lv/x", // «https://b.lv/1», https://schema.org') == {"https://a.lv/x", "https://b.lv/1"}
    assert in_force("<b>Statuss:</b> <i>Spēkā  esošs</i>".replace("  ", " ")) and not in_force("Statuss: Zaudējis spēku")
    print("selftest: OK")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    _selftest() if "--selftest" in sys.argv else main("--site" in sys.argv)
