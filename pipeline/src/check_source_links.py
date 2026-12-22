"""Открываются ли ссылки на источники у подтверждённых фактов.

У каждого факта на сайте стоит ссылка «источник» (правило 5 CLAUDE.md). Вузы
удаляют и переносят страницы: 2026-12-22 нашёлся удалённый PDF правил RSU, на
который ссылались 42 факта, — на карточках стояла ссылка в никуда. Скрипт
берёт адреса из снимка подтверждений (docs/backups/verified-facts.json) и
открывает каждый по правилам polite.py; в базу ничего не пишет. Что делать с
мёртвой ссылкой, решает человек: сам факт мог и не измениться.

Около 230 адресов, половина на lu.lv, поэтому прогон занимает несколько минут.

  python src/check_source_links.py --selftest
  python src/check_source_links.py
"""

from __future__ import annotations

import json
import sys
import urllib.error
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlparse

SNAPSHOT = Path(__file__).resolve().parents[2] / "docs" / "backups" / "verified-facts.json"

# Сайты, которые закрываются от автоматических посетителей: ссылки на них
# открывает владелец.
BY_HAND = ("turiba.lv", "tsi.lv", "lma.lv", "lka.edu.lv", "malnavaskoledza.lv", "rgsl.edu.lv",
           "vienotauznemsana.lv", "va.lv", "vid.gov.lv", "likumi.lv")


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


def by_hand(url: str) -> bool:
    host = urlparse(url).netloc
    return any(host == site or host.endswith("." + site) for site in BY_HAND)


def _status(url: str) -> int | str:
    import polite

    try:
        with polite.open_url(quote(url, safe=":/?&=%#+,;@!()*'$~[]"), timeout=20) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except Exception as error:  # noqa: BLE001 — один сайт не мешает остальным
        return f"{type(error).__name__}: {str(error)[:80]}"


def main() -> None:
    from dotenv import load_dotenv

    load_dotenv()
    cited = cited_urls(json.loads(SNAPSHOT.read_text(encoding="utf-8")))
    hosts: dict[str, list[str]] = defaultdict(list)
    for url in cited:
        if not by_hand(url):
            hosts[urlparse(url).netloc].append(url)

    # разные сайты — одновременно, один сайт — по очереди и с паузой (polite)
    def check_host(host: str) -> list[tuple[str, int | str]]:
        return [(url, _status(url)) for url in hosts[host]]

    with ThreadPoolExecutor(12) as pool:
        results = [pair for pairs in pool.map(check_host, hosts) for pair in pairs]
    broken = [(url, status) for url, status in results if status != 200]
    print(f"Адресов источников {len(cited)}, проверено {len(results)}, не открылось {len(broken)}")
    for url, status in broken:
        print(f"  {status}: {url} — {dict(cited[url])}")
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
    print("selftest: OK")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    _selftest() if "--selftest" in sys.argv else main()
