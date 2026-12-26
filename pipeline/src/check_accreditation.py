"""Совпадает ли список программ без аккредитации с официальным реестром AIKA.

На карточках таких программ стоит пометка со ссылкой на реестр. Список лежит в
src/lib/accreditation-gaps.json и правится руками: вуз получает аккредитацию в
любой день, и устаревшая пометка ему вредит. Скрипт читает одну страницу
реестра («действующие, но не аккредитованные») и говорит, что разошлось; ни в
базу, ни в список он не пишет. Запускать перед выпуском и раз в месяц.

  python src/check_accreditation.py --selftest
  python src/check_accreditation.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

GAPS = Path(__file__).resolve().parents[2] / "src" / "lib" / "accreditation-gaps.json"
REGISTRY = ("https://eplatforma.aika.lv/index.php?r=site%2Fprogram%2Flist"
            "&AccreditationStatus=not-accreditated&Status=active&detail-search=1")


def parse(page: str) -> dict[int, tuple[str, str | None]]:
    """Номер программы в реестре -> (название, дата окончания или None, если аккредитации не было)."""
    total = re.search(r"(\d+)\s+rezultāt", page)
    links = list(re.finditer(r'<a[^>]+href="[^"]*program(?:%2F|/)view&(?:amp;)?id=(\d+)"[^>]*>(.*?)</a>', page, re.S))
    found: dict[int, tuple[str, str | None]] = {}
    for index, link in enumerate(links):
        end = links[index + 1].start() if index + 1 < len(links) else len(page)
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page[link.end():end])))
        expired = re.search(r"(\d\d)\.(\d\d)\.(\d{4}) Beidzies", text)
        if not expired and "Nav iekļauta akreditācijas lapā" not in text:
            raise ValueError(f"реестр: непонятный статус у программы {link[1]}: {text[:120]}")
        name = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", link[2]))).strip()
        found[int(link[1])] = (name, f"{expired[3]}-{expired[2]}-{expired[1]}" if expired else None)
    # Пустой или неполный ответ не должен читаться как «все аккредитованы».
    if not total or int(total[1]) != len(found):
        raise ValueError(f"реестр: на странице {len(found)} программ, а заявлено {total[1] if total else 'неизвестно'}")
    return found


def differences(gaps: dict, registry: dict[int, tuple[str, str | None]]) -> list[str]:
    problems = []
    for key, gap in gaps["programmes"].items():
        row = registry.get(gap["registryId"])
        if row is None:
            problems.append(f"{key}: в списке без аккредитации больше нет — пометку снять")
        elif row[1] != gap["expiredOn"]:
            problems.append(f"{key}: в реестре дата {row[1]}, у нас {gap['expiredOn']}")
    known = {gap["registryId"] for gap in gaps["programmes"].values()} | {int(number) for number in gaps["notInCatalogue"]}
    problems += [f"новая в реестре: {number} «{name}», срок {expired} — есть ли она в каталоге?"
                 for number, (name, expired) in registry.items() if number not in known]
    return problems


def main() -> None:
    from dotenv import load_dotenv

    import polite

    load_dotenv()
    registry = parse(polite.fetch_text(REGISTRY))
    problems = differences(json.loads(GAPS.read_text(encoding="utf-8")), registry)
    print(f"В реестре без аккредитации {len(registry)}, расхождений {len(problems)}")
    for problem in problems:
        print(f"  {problem}")
    if problems:
        raise SystemExit(1)


def _selftest() -> None:
    row = '<a href="/index.php?r=site%2Fprogram%2Fview&amp;id={}">{}</a><div>{}</div>'
    page = (row.format(1, "Psiholoģija", "<i></i> Nav iekļauta akreditācijas lapā")
            + row.format(2, "Datorsistēmas", "29.08.2026<br> Beidzies akreditācijas termiņš") + "<b>2 rezultāti</b>")
    registry = parse(page)
    assert registry == {1: ("Psiholoģija", None), 2: ("Datorsistēmas", "2026-08-29")}, registry
    for broken in (page.replace("2 rezultāti", "3 rezultāti"), "<html></html>", page.replace("Beidzies", "")):
        try:
            parse(broken)
        except ValueError:
            continue
        raise AssertionError("неполная страница принята за полную")
    gaps = {"programmes": {"a/x": {"registryId": 2, "expiredOn": "2026-08-29"}}, "notInCatalogue": {"1": "Psiholoģija"}}
    assert differences(gaps, registry) == []
    assert len(differences(gaps, {3: ("Jauna", None)})) == 2, "снятая и новая"
    print("selftest: OK")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    _selftest() if "--selftest" in sys.argv else main()
