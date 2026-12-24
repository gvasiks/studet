"""Найти страницу NIID для программ, собранных с сайтов самих вузов.

Зачем. enrich_niid_details.py берёт диплом, описание и срок аккредитации со
страницы программы в NIID.lv, но знает её адрес только у программ, которые
из NIID и собраны (programme.source_url). У программ с собственным
сборщиком вуза такой ссылки нет. Этот скрипт находит её по ЛАТЫШСКОМУ
названию и уровню и записывает в programme.niid_url — после
этого enrich_niid_details.py заполняет такую программу наравне с остальными.

Работает для программ, у которых в каталоге есть латышское название (в NIID
все названия латышские). До 2026-12-14 найденный адрес писался в
details_source_url — у РТУ, RAI и других он там и остался. Теперь у NIID своя
колонка: у ЛУ, RSU, LKA и других details_source_url занят английской
страницей вуза, с которой взято английское описание, а их латышские названия
появились 13–14 декабря (fill_latvian_names.py).

Правило сопоставления — строгое, без догадок:
- сравнивается нормализованное название (регистр, пробелы, кавычки, хвост
  вида «(angļu valodā)») и уровень обучения;
- если в NIID у этого вуза на этом уровне РОВНО одна программа с таким
  названием — это она;
- если ни одной или несколько (например, академическая и профессиональная
  программы с одним названием) — программа пропускается и попадает в отчёт.
  Неверно привязанная страница показала бы человеку чужой диплом.

Три уточнения (2026-10-04, разбор 25 несопоставленных программ):
- тип NIID «programma ar kodu 44» (профессиональная программа 6-го уровня
  после короткого цикла) считается бакалавриатом — так эти программы
  записаны в каталоге;
- у РТУ несколько программ с одним названием различает вторая буква кода
  программы (RTU_TYPE_CODES) — она однозначно соответствует типу программы
  в NIID;
- названия, которые автоматически не совпадают, привязаны вручную
  (MANUAL_PAGES): отличаются от NIID словом, знаком или пометкой в скобках,
  либо в NIID две записи с одним названием.
Специализация в скобках («(pilots)», «(Ikonogrāfija)») — НЕ хвост: такие
программы автоматически не привязываются, только по решению владельца.

  python src/match_niid_by_name.py             # только отчёт
  python src/match_niid_by_name.py --apply     # записать найденные адреса
  python src/match_niid_by_name.py lu rsu      # только перечисленные вузы
  python src/match_niid_by_name.py --selftest  # самотест без сети и базы

Записывается только niid_url и только там, где он пуст.
verified_at и остальные поля не трогаются.
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from urllib.parse import urljoin

# level_1 в NIID: 7 — бакалавриат и короткие программы, 8 — магистратура,
# 9 — докторантура (см. sources/niid_colleges.py)
NIID_LEVELS = ("7", "8", "9")

# Название вуза в NIID, если оно отличается от university.name_lv в каталоге.
# Ключ — university.slug. Дополняется, когда отчёт покажет «в NIID 0 программ».
PROVIDER_NAMES: dict[str, list[str]] = {
    "riseba": ['Biznesa, mākslas un tehnoloģiju augstskola "RISEBA"'],
    "turiba": ["Biznesa augstskola Turība"],
}

# Вторая буква кода программы РТУ (slug «bcb-31000» -> «C») -> код типа
# программы в NIID. Проверено 2026-10-04 на 151 уже привязанной программе:
# соответствие без единого исключения. Нужно только там, где в NIID у РТУ
# несколько программ с одним названием на одном уровне.
RTU_TYPE_CODES = {"B": "43", "C": "42", "M": "45", "G": "47", "K": "41", "D": "51"}

# Привязка вручную: (university.slug, programme.slug) -> страница NIID.
# Только для названий, которые отличаются от NIID одним словом и потому не
# совпадают автоматически. Страница принимается, только пока она есть в
# списке вуза в NIID.
MANUAL_PAGES: dict[tuple[str, str], str] = {
    # «Eiropas valodu un kultūras studijas» у нас, «…kultūru studijas» в NIID
    ("rtu", "hbe"): "https://www.niid.lv/niid_search/program/435",
    # «…savstarpēji saistītu sistēmu…» у нас, «…savienotu… (MERIT)» в NIID
    ("rtu", "dms-33000"): "https://www.niid.lv/niid_search/program/28240",
    # Решение владельца 2026-10-04: в NIID у этих программ в названии стоит
    # специализация, а другой записи программы у вуза нет — привязываем к ней.
    # «Bībeles māksla» -> «Bībeles māksla (Ikonogrāfija)»
    ("ekra", "biblijas-maksla-bachelor"): "https://www.niid.lv/niid_search/program/189",
    ("ekra", "biblijas-maksla-master"): "https://www.niid.lv/niid_search/program/17277",
    # «Gaisa transportsistēmu vadība un ekspluatācija» -> «… (pilots)»
    ("rai", "gtve-lv"): "https://www.niid.lv/niid_search/program/8377",
    ("rai", "gtve-en"): "https://www.niid.lv/niid_search/program/8377",
    # 2026-12-14: ЛУ, RSU и другие — сопоставлено вручную по названию, степени и
    # квалификации.
    # в NIID опечатка: «Vēsture un arheloģija»
    ("lu", "history-and-archeology"): "https://www.niid.lv/niid_search/program/370",
    ("lu", "history-master"): "https://www.niid.lv/niid_search/program/422",
    # у нас «… (Rīgā un filiālēs)»
    ("lu", "primary-education-teacher"): "https://www.niid.lv/niid_search/program/14447",
    ("lu", "social-work-in-riga-and-ul-branches"): "https://www.niid.lv/niid_search/program/25222",
    ("lu", "preschool-teacher-college"): "https://www.niid.lv/niid_search/program/4292",
    ("lu", "sports-coach-college"): "https://www.niid.lv/niid_search/program/25218",
    # второй «Skolotājs» в NIID (25686) — годичная программа после высшего
    ("lu", "professional-bachelor-study-programme-teacher"): "https://www.niid.lv/niid_search/program/437",
    # код 44: у нас магистратура, по NIID — после первого цикла
    ("lu", "translate-to-anglu-latviesu-valodas-ka-svesvalodas-skolotajs-master"): "https://www.niid.lv/niid_search/program/28419",
    ("lu", "translate-to-anglu-specialas-izglitibas-skolotajs-vai-skolotajs-logopeds-master"): "https://www.niid.lv/niid_search/program/28418",
    # докторантуры: «Dabaszinātnes (Bioloģija)» в NIID, «Dabaszinātnes: Bioloģija» у нас
    ("lu", "computer-science-and-mathematics-computer-science-and-electronics-lv-doctoral"): "https://www.niid.lv/niid_search/program/26812",
    ("lu", "computer-science-and-mathematics-mathematics-lv-doctoral"): "https://www.niid.lv/niid_search/program/27321",
    ("lu", "natural-sciences-biology-lv-doctoral"): "https://www.niid.lv/niid_search/program/396",
    ("lu", "natural-sciences-chemistry-lv-doctoral"): "https://www.niid.lv/niid_search/program/26513",
    ("lu", "natural-sciences-earth-sciences-physical-geography-and-environmental-sciences-lv-doctoral"): "https://www.niid.lv/niid_search/program/26509",
    ("lu", "natural-sciences-physics-astronomy-lv-doctoral"): "https://www.niid.lv/niid_search/program/26508",
    ("lu", "natural-sciences-social-and-economic-geography-lv-doctoral"): "https://www.niid.lv/niid_search/program/26510",
    # у нас в скобках перечислены отделения
    ("du", "language-and-culture-studies"): "https://www.niid.lv/niid_search/program/60",
    # у нас в скобках перечислены подпрограммы
    ("riseba", "public-relations-and-advertising-management-full_time-lv"): "https://www.niid.lv/niid_search/program/1868",
    # академическая; 28535 — подпрограмма профессиональной «Mūzika un skatuves māksla»
    ("jvlma", "musicology-master"): "https://www.niid.lv/niid_search/program/120",
    # две «Māszinības»: 633 — Рига, 21015 — Лиепая (по ссылке на сайт RSU в NIID)
    ("rsu", "nursing-lv"): "https://www.niid.lv/niid_search/program/633",
    ("rsu", "nursing-liepaja-branch-0"): "https://www.niid.lv/niid_search/program/21015",
    # «Ortozēšana - protezēšana» в NIID
    ("rsu", "orthotics-and-prosthetics"): "https://www.niid.lv/niid_search/program/726",
    # одна запись NIID на Ригу и Лиепаю
    ("rsu", "sports-coach-liepaja-branch"): "https://www.niid.lv/niid_search/program/28571",
    # в NIID — «Ārstniecība», квалификация та же; ссылка ведёт на /arsta-paligs
    ("rsu", "physician-assistant-liepaja-branch"): "https://www.niid.lv/niid_search/program/456",
    # академическая
    ("rsu", "law-1"): "https://www.niid.lv/niid_search/program/4281",
    # профессиональная
    ("rsu", "law-professional-2"): "https://www.niid.lv/niid_search/program/733",
}

# Английские программы, собранные с английских страниц вузов (латышского
# названия у них нет). Сопоставлено 2026-12-24 вручную по названию, степени и
# сроку; взяты только записи, где NIID сам называет английский язык. BSA здесь
# нет намеренно: цена там зависит от гражданства, а NIID называет одну.
MANUAL_PAGES |= {
    ("du", "eastern-european-cultural-and-business-relations-en"): "https://www.niid.lv/niid_search/program/4900",
    ("du", "language-and-culture-studies-en"): "https://www.niid.lv/niid_search/program/60",
    ("eka", "business-administration-en"): "https://www.niid.lv/niid_search/program/4348",
    ("eka", "circular-economy-and-social-entrepreneurship-en"): "https://www.niid.lv/niid_search/program/26592",
    ("eka", "information-technologies-programming-en"): "https://www.niid.lv/niid_search/program/20860",
    ("eka", "international-cultural-project-management-en"): "https://www.niid.lv/niid_search/program/26594",
    ("eka", "management-en"): "https://www.niid.lv/niid_search/program/2074",
    ("eka", "marketing-en"): "https://www.niid.lv/niid_search/program/26595",
    ("lka", "creative-industries-and-growth-management-en"): "https://www.niid.lv/niid_search/program/25733",
    ("lka", "professional-doctoral-study-programme-in-arts-arts-sub-programme-audiovisual-arts-theatre-and-contemporary-dance"): "https://www.niid.lv/niid_search/program/26080",
    ("rsu", "social-work-children-and-youth-0"): "https://www.niid.lv/niid_search/program/20510",
    ("tsi", "aviation-transport-en"): "https://www.niid.lv/niid_search/program/16405",
    ("tsi", "business-and-management-bachelor-en"): "https://www.niid.lv/niid_search/program/573",
    ("tsi", "business-and-management-en"): "https://www.niid.lv/niid_search/program/578",
    ("tsi", "computer-engineering-and-electronics-en"): "https://www.niid.lv/niid_search/program/28598",
    ("tsi", "computer-engineering-en"): "https://www.niid.lv/niid_search/program/571",
    ("tsi", "computer-science-cybersecurity-en"): "https://www.niid.lv/niid_search/program/28639",
    ("tsi", "computer-sciences-double-degree-artificial-intelligence"): "https://www.niid.lv/niid_search/program/25745",
    ("tsi", "computer-sciences-en"): "https://www.niid.lv/niid_search/program/572",
    ("tsi", "computer-sciences-master-en"): "https://www.niid.lv/niid_search/program/577",
    ("tsi", "digital-economy-and-business"): "https://www.niid.lv/niid_search/program/26819",
    ("tsi", "double-degree-in-aviation-management-and-sustainability-professional-masters-programme"): "https://www.niid.lv/niid_search/program/26820",
    ("tsi", "double-degree-in-computer-sciencedata-analytics-and-artificial-intelligence"): "https://www.niid.lv/niid_search/program/26818",
    ("tsi", "double-degree-in-management-of-information-systems-it-project-management"): "https://www.niid.lv/niid_search/program/28520",
    ("tsi", "double-degree-in-robotics-and-artificial-intelligence"): "https://www.niid.lv/niid_search/program/28638",
    ("tsi", "management-of-information-systems-en"): "https://www.niid.lv/niid_search/program/6531",
    ("tsi", "robotics-en"): "https://www.niid.lv/niid_search/program/25237",
    ("tsi", "telematics-and-logistics"): "https://www.niid.lv/niid_search/program/575",
    ("tsi", "transport-and-business-logistics-en"): "https://www.niid.lv/niid_search/program/581",
    ("tsi", "transport-and-logistics"): "https://www.niid.lv/niid_search/program/17576",
    ("turiba", "aesthetic-cosmetology"): "https://www.niid.lv/niid_search/program/133",
    ("turiba", "business-administration"): "https://www.niid.lv/niid_search/program/891",
    ("turiba", "business-administration-1"): "https://www.niid.lv/niid_search/program/23863",
    ("turiba", "business-administration-2"): "https://www.niid.lv/niid_search/program/897",
    ("turiba", "business-logistics-management"): "https://www.niid.lv/niid_search/program/24839",
    ("turiba", "business-psychology-and-human-resource-management"): "https://www.niid.lv/niid_search/program/24841",
    ("turiba", "communication-management"): "https://www.niid.lv/niid_search/program/555",
    ("turiba", "computer-systems"): "https://www.niid.lv/niid_search/program/24992",
    ("turiba", "computer-systems-1"): "https://www.niid.lv/niid_search/program/26527",
    ("turiba", "information-technology"): "https://www.niid.lv/niid_search/program/28330",
    ("turiba", "law-science"): "https://www.niid.lv/niid_search/program/2076",
    ("turiba", "management-science"): "https://www.niid.lv/niid_search/program/2077",
    ("turiba", "strategic-communication-management"): "https://www.niid.lv/niid_search/program/27200",
    ("turiba", "tourism-and-hospitality-management"): "https://www.niid.lv/niid_search/program/557",
    ("turiba", "tourism-strategic-management"): "https://www.niid.lv/niid_search/program/895",
}

# Хвосты в скобках, которые сборщики вузов добавляют к названию, а NIID нет.
_LANGUAGE_SUFFIX = re.compile(r"\((?:angļu|latviešu|krievu)\s+valodā\)", re.IGNORECASE)
# Пометки в скобках, не относящиеся к названию: «(kopīga programma ar Banku
# augstskolu)» у РТУ, «(uzņemšana plānota 2027./28. studiju gadā)» в NIID.
# Специализации («(pilots)») сюда не входят и остаются частью названия.
# У LKA такая пометка есть почти у каждой записи: «(Uzņemšana 2026./27. gadā)»,
# «(Uzņemšanas gads tiks precizēts)».
# Продолжительность в конце названия ЛУ — «Klīniskā optometrija (2 gadi)» — в
# NIID не пишут: обе наши программы ведут к одной записи.
_NOTE_SUFFIX = re.compile(r"\((?:kopīga programma|uzņemšan|\d+(?:,\d+)? gad[is]\))[^)]*\)?", re.IGNORECASE)


def type_code(kind: str) -> str | None:
    """«… - 6. LKI (programma ar kodu 44)» -> «44»."""
    match = re.search(r"kodu\s+(\d+)", kind)
    return match.group(1) if match else None


def extra_level(kind: str) -> str | None:
    """Уровень каталога для типов NIID, которых не знает сборщик колледжей."""
    # 49 — врач, стоматолог, фармацевт (5–6 лет, без деления на ступени): в
    # каталоге это бакалавриат; 48 — профессиональная программа после него
    return {"44": "bachelor", "49": "bachelor", "48": "master"}.get(type_code(kind) or "")


def rtu_type_code(slug: str) -> str | None:
    """Slug программы РТУ («bcb-31000») -> код типа программы в NIID («42»)."""
    return RTU_TYPE_CODES.get(slug[1].upper()) if len(slug) > 1 else None


def normalize(name: str) -> str:
    """Название для сравнения: без регистра, кавычек, хвоста про язык и лишних пробелов."""
    text = _LANGUAGE_SUFFIX.sub(" ", name)
    text = _NOTE_SUFFIX.sub(" ", text)
    text = text.replace("–", "-").replace("—", "-")
    text = re.sub(r"[\"'“”„«»`]", "", text)
    text = re.sub(r"\s*-\s*", " - ", text)
    return re.sub(r"\s+", " ", text).strip().casefold()


def build_index(entries: list[tuple[str, str, str]]) -> dict[tuple[str, str], set[str]]:
    """(уровень, нормализованное название) -> адреса страниц NIID.

    entries — (уровень каталога, название NIID, адрес). Множество, а не одно
    значение: совпадение считается, только когда адрес ровно один.
    """
    index: dict[tuple[str, str], set[str]] = defaultdict(set)
    for level, name, url in entries:
        index[(level, normalize(name))].add(url)
    return index


def find_match(
    index: dict[tuple[str, str], set[str]],
    level: str,
    name_lv: str,
    type_codes: dict[str, str | None] | None = None,
    wanted_code: str | None = None,
) -> tuple[str | None, str]:
    """Адрес страницы или None и причина: 'ok' | 'нет в NIID' | 'несколько в NIID'.

    type_codes (адрес -> код типа программы в NIID) и wanted_code — подсказка
    для случая «несколько»: если ровно у одной из страниц нужный тип, это она.
    """
    urls = index.get((level, normalize(name_lv)), set())
    if len(urls) > 1 and type_codes and wanted_code:
        urls = {url for url in urls if type_codes.get(url) == wanted_code} or urls
    if len(urls) == 1:
        return next(iter(urls)), "ok"
    return None, "нет в NIID" if not urls else "несколько в NIID"


def clean_url(href: str, base_url: str) -> str:
    """Адрес страницы программы без параметров поиска (?qy=&tg=&level_1=7)."""
    return urljoin(base_url, href).split("?", 1)[0]


def main(apply: bool, only: set[str]) -> None:
    from dotenv import load_dotenv
    from playwright.sync_api import sync_playwright

    import polite
    from db import fetch_all, get_service_client
    from db_retry import execute
    from sources import niid_colleges as base

    load_dotenv()
    polite.install()
    client = get_service_client()

    rows = fetch_all(
        lambda: client.table("programme")
        .select(
            "id, slug, name_lv, degree_level, source_url, details_source_url, niid_url, "
            "university:university_id!inner(slug, name_lv, country)"
        )
        .eq("university.country", "LV")
        .is_("niid_url", "null")
        .order("id")
    )
    # программы, чья страница NIID уже известна, enrich_niid_details.py берёт сам
    rows = [
        row
        for row in rows
        # без латышского названия — только привязанные вручную
        if (row["name_lv"] or (row["university"]["slug"], row["slug"]) in MANUAL_PAGES)
        and "niid.lv" not in (row["source_url"] or "")
        and "niid.lv" not in (row["details_source_url"] or "")
        and (not only or row["university"]["slug"] in only)
    ]
    by_university: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_university[row["university"]["slug"]].append(row)

    print(
        f"программ без страницы NIID (с латышским названием или привязкой вручную): {len(rows)}, вузов: {len(by_university)}"
        + ("" if apply else " (сухой прогон — запись только с --apply)")
    )

    total_matched = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        for slug, programmes in sorted(by_university.items()):
            providers = PROVIDER_NAMES.get(slug) or [programmes[0]["university"]["name_lv"]]
            entries: list[tuple[str, str, str]] = []
            type_codes: dict[str, str | None] = {}
            for provider in providers:
                for niid_level in NIID_LEVELS:
                    found, _ = base._scrape_provider(page, provider, niid_level)
                    for entry in found:
                        kind = entry["fields"].get("Programmas veids", "")
                        # код 49 NIID называет вторым циклом, в каталоге это бакалавриат
                        level = "bachelor" if type_code(kind) == "49" else base._college_level(kind) or extra_level(kind)
                        if level is not None:
                            url = clean_url(entry["href"], base.BASE_URL)
                            entries.append((level, entry["name"], url))
                            type_codes[url] = type_code(kind)
            index = build_index(entries)
            known_urls = {url for _, _, url in entries}

            matched: list[tuple[dict, str]] = []
            skipped: dict[str, list[str]] = defaultdict(list)
            for programme in programmes:
                manual = MANUAL_PAGES.get((slug, programme["slug"]))
                if manual:
                    # ручная привязка действует, пока страница есть у вуза в NIID
                    if manual in known_urls:
                        url, reason = manual, "ok"
                    else:
                        url, reason = None, "страницы из MANUAL_PAGES нет в NIID"
                else:
                    url, reason = find_match(
                        index,
                        programme["degree_level"],
                        programme["name_lv"],
                        type_codes,
                        rtu_type_code(programme["slug"]) if slug == "rtu" else None,
                    )
                if url:
                    matched.append((programme, url))
                else:
                    skipped[reason].append(f"{programme['name_lv'] or programme['slug']} [{programme['degree_level']}]")

            print(
                f"\n{slug} ({', '.join(providers)}): в NIID {len({url for _, _, url in entries})} программ; "
                f"у нас {len(programmes)}; найдено {len(matched)}"
            )
            for programme, url in matched:
                print(f"  найдено: {programme['name_lv'] or '—'} [{programme['degree_level']}] ({programme['slug']}) -> {url}")
            for reason, names in skipped.items():
                unique = sorted(set(names))
                print(f"  {reason}: {len(names)} — " + "; ".join(unique[:12]) + (" …" if len(unique) > 12 else ""))

            if apply:
                # по одному адресу на несколько программ (потоки на разных
                # языках, города) — одним запросом на адрес
                ids_by_url: dict[str, list[str]] = defaultdict(list)
                for programme, url in matched:
                    ids_by_url[url].append(programme["id"])
                for url, ids in ids_by_url.items():
                    # с повтором при временном сбое базы
                    execute(client.table("programme").update({"niid_url": url}).in_("id", ids))
            total_matched += len(matched)

        browser.close()

    print("\n" + polite.report_and_reset())
    print(f"найдено всего: {total_matched} из {len(rows)}" + (" — записано" if apply else ""))
    if apply and total_matched:
        print("Дальше: python src/enrich_niid_details.py --apply")


def selftest() -> None:
    assert normalize("  Būvniecība  (angļu valodā) ") == "būvniecība"
    assert normalize("Jūras transports – kuģa vadīšana") == normalize("Jūras transports - kuģa vadīšana")
    assert normalize("“Datorsistēmas”") == "datorsistēmas"
    assert normalize("Vides Inženierija") == normalize("vides inženierija")
    assert normalize("Būvniecība") != normalize("Būvniecības vadība")

    index = build_index(
        [
            ("bachelor", "Vides inženierija", "https://niid/1"),
            ("master", "Vides inženierija", "https://niid/2"),
            ("master", "Tiesību zinātne", "https://niid/3"),
            ("master", "Tiesību zinātne", "https://niid/4"),  # академическая и профессиональная
            ("bachelor", "Arhitektūra", "https://niid/5"),
            ("bachelor", "Arhitektūra", "https://niid/5"),  # одна запись в двух списках — не дубль
        ]
    )
    assert find_match(index, "bachelor", "Vides inženierija (angļu valodā)") == ("https://niid/1", "ok")
    assert find_match(index, "master", "Vides inženierija") == ("https://niid/2", "ok"), "уровень различает"
    assert find_match(index, "master", "Tiesību zinātne") == (None, "несколько в NIID")
    assert find_match(index, "doctoral", "Vides inženierija") == (None, "нет в NIID")
    assert find_match(index, "bachelor", "Arhitektūra") == ("https://niid/5", "ok")

    assert clean_url("/niid_search/program/743?qy=&tg=&level_1=7", "https://www.niid.lv") == "https://www.niid.lv/niid_search/program/743"

    # пометки в скобках — не часть названия; специализация — часть
    assert normalize("Finanšu pārvaldības informācijas sistēmas (kopīga programma ar Banku augstskolu)") == normalize("Finanšu pārvaldības informācijas sistēmas")
    assert normalize("Datorzinātne un organizāciju tehnoloģijas (uzņemšana plānota 2027./28. studiju gadā)") == normalize("Datorzinātne un organizāciju tehnoloģijas")
    assert normalize("Laikmetīgās dejas māksla (Uzņemšanas gads tiks precizēts)") == "laikmetīgās dejas māksla"
    assert normalize("Klīniskā optometrija (2 gadi)") == normalize("Grāmatvedība (1,5 gadi)").replace("grāmatvedība", "klīniskā optometrija")
    assert normalize("Finanšu ekonomika (1 gads)") == "finanšu ekonomika"
    assert normalize("Gaisa transportsistēmu vadība un ekspluatācija (pilots)") != normalize("Gaisa transportsistēmu vadība un ekspluatācija")
    assert normalize("Bībeles māksla (Ikonogrāfija)") != normalize("Bībeles māksla")

    kind_44 = "Pirmā cikla profesionālā studiju programma pēc īsā vai pirmā cikla - 6. LKI (programma ar kodu 44)"
    assert type_code(kind_44) == "44" and extra_level(kind_44) == "bachelor"
    assert extra_level("Arodizglītība - 3. LKI (programma ar kodu 22)") is None
    assert type_code("bez koda") is None

    assert rtu_type_code("bcb-31000") == "42" and rtu_type_code("bbb-31000") == "43"
    assert rtu_type_code("dmd-33000") == "45" and rtu_type_code("dgd-33000") == "47"
    assert rtu_type_code("uiv-0j000-riga") is None, "неизвестная буква — подсказки нет"

    codes = {"https://niid/3": "45", "https://niid/4": "47"}
    assert find_match(index, "master", "Tiesību zinātne", codes, "47") == ("https://niid/4", "ok")
    assert find_match(index, "master", "Tiesību zinātne", codes, "45") == ("https://niid/3", "ok")
    assert find_match(index, "master", "Tiesību zinātne", codes, "51") == (None, "несколько в NIID"), "нужного типа нет — не угадываем"
    assert find_match(index, "master", "Tiesību zinātne", codes, None) == (None, "несколько в NIID")
    assert find_match(index, "master", "Tiesību zinātne", {"https://niid/3": "45", "https://niid/4": "45"}, "45") == (None, "несколько в NIID")
    print("самотест пройден")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    if "--selftest" in sys.argv:
        selftest()
    else:
        main("--apply" in sys.argv, {arg for arg in sys.argv[1:] if not arg.startswith("--")})
