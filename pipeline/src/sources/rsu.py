"""Rīgas Stradiņa universitāte (Rīga Stradiņš University) — английский
раздел сайта, страницы программ /en/study-programme/<slug>.

Структура найдена вручную в браузере 2026-09-19: списки программ —
/en/undergraduate-programmes, /en/postgraduate-programmes,
/en/doctoral-studies; каждая программа — отдельная страница с блоком
"Programme Fact File" (одинаковый на всех 58 страницах):

  Study direction / уровень ("Bachelor’s study programme", "First level
  study programme", "Second level study programme", "Professional
  Master’s study programme", "3. cikla (Doktora) study programme") /
  accredited until dd.mm.yyyy / Degree conferred / Language: X / ECTS /
  Study location / "N years" / расписание / Places: "N government
  subsidised", "N full fee" / "N EUR/year".

Не вошло: Graduate Medical Training (резидентура, /en/graduate-medical-
training) — там нет страниц /study-programme/, это отдельный формат.

Уровень берётся из строки карточки, а не из раздела списка: в разделе
"Undergraduate" лежат и колледжный уровень ("First level"), и
одноуровневые профессиональные программы ("Second level" — медицина,
стоматология, фармация; у ЛУ те же программы в каталоге как bachelor).

Стоимость ставится только когда на странице ровно одно значение
"N EUR/year": у части программ их два ("3800 EUR/year", "900
EUR/year") при двух типах мест ("full fee" и "paid*"), и какое к какому
относится — из текста не следует. Лучше пусто, чем угаданное (правило 6
CLAUDE.md всё равно требует подтверждения человеком).

Язык обучения — из строки "Language:"; у RSU каждый язык — отдельная
страница ("Dentistry" и "Dentistry (LV)"), так что дублей внутри одной
страницы не бывает.

Программа с надписью "No enrolment in this programme in the Academic Year …"
пропускается и поэтому скрыта с сайта; снимет RSU надпись — вернётся сама
(решение владельца 2026-12-25, тогда таких было три магистратуры).
"""

from __future__ import annotations

import re
from datetime import date

from playwright.sync_api import Page, sync_playwright

from models import ProgrammeDraft, UniversityDraft

BASE_URL = "https://www.rsu.lv"

LISTING_PAGES = [
    f"{BASE_URL}/en/undergraduate-programmes",
    f"{BASE_URL}/en/postgraduate-programmes",
    f"{BASE_URL}/en/doctoral-studies",
]

UNIVERSITY = UniversityDraft(
    slug="rsu",
    name_lv="Rīgas Stradiņa universitāte",
    name_en="Rīga Stradiņš University",
    kind="public",
    city="riga",
    website_url=BASE_URL,
    source_url=f"{BASE_URL}/en/study-programmes",
)

CITY_KEYS = {"rīga": "riga", "liepāja": "liepaja", "daugavpils": "daugavpils"}


def _degree_level(level_line: str) -> str:
    lowered = level_line.lower()
    if "cikla" in lowered or "phd" in lowered:
        return "doctoral"
    if "first level" in lowered:
        return "college"
    if "master" in lowered or "doctor's" in lowered:
        return "master"
    return "bachelor"


def _fact_file(body_text: str) -> str:
    start = body_text.find("Programme Fact File")
    if start < 0:
        return ""
    end = body_text.find("Director of Programme", start)
    return body_text[start : end if end > 0 else start + 1500]


def _find(pattern: str, text: str) -> str | None:
    match = re.search(pattern, text)
    return match.group(1).strip() if match else None


def _parse_duration(fact: str) -> float | None:
    raw = _find(r"(\d+(?:[.,]\d+)?)\s*years?", fact)
    return float(raw.replace(",", ".")) if raw else None


def _parse_accreditation(fact: str) -> date | None:
    match = re.search(r"accredited until (\d{2})\.(\d{2})\.(\d{4})", fact)
    if not match:
        return None
    day, month, year = (int(part) for part in match.groups())
    try:
        return date(year, month, day)
    except ValueError:
        return None


def _parse_study_mode(fact: str) -> str:
    # расписание — между сроком обучения и "Places:"
    match = re.search(r"years?\s*\*?\s*\n(.*?)Places", fact, re.DOTALL)
    schedule = match.group(1).strip() if match else ""
    if "distance" in schedule.lower():
        return "distance"
    # Очная учёба — 60 ECTS в год. До 2026-12-24 судили по расписанию: всё, где нет
    # слова «weekdays», считалось заочным, и «M T W Th F» у Midwifery — тоже.
    ects = _find(r"ECTS:\s*(\d+)", fact)
    years = _parse_duration(fact)
    if not ects or not years or int(ects) / years >= 55:
        return "full_time"
    return "part_time"


def _parse_places(fact: str) -> tuple[str | None, int | None]:
    def count(label: str) -> int:
        match = re.search(rf"(\d+)\s+{label}", fact)
        return int(match.group(1)) if match else 0

    subsidised = count("government subsidised")
    paying = count("full fee") + count("paid")
    # «36 government subsidised» и ниже «4000 EUR/year» — платно тоже можно: у
    # программы только с бюджетом цены на странице нет. NIID говорит то же.
    if subsidised and (paying or "EUR/year" in fact):
        return "both", subsidised
    if subsidised:
        return "budget", subsidised
    # «full fee» бывает и без числа мест. Ни одной пометки — неизвестно, а не
    # «платно» (до 2026-12-24 подставлялось).
    return ("paid" if re.search(r"full fee|\bpaid\b", fact) else None), None


def _parse_fee(fact: str) -> float | None:
    """Две цены («4000 EUR/year», мелким «2000 EUR/year») — полная и на местах с
    доплатой вуза (в NIID она названа «līdzfinansētajās studiju vietās»); берём
    полную, она первая и больше. До 2026-12-25 при двух ценах не бралась никакая."""
    values = list(dict.fromkeys(int(v.replace(" ", "")) for v in re.findall(r"(\d[\d ]*\d|\d)\s*EUR/year", fact)))
    if len(values) == 1 or (len(values) == 2 and values[0] > values[1]):
        return float(values[0])
    return None


# У части английских программ на странице вместо цены ссылка «Table of Tuition Fees».
FEES_IN_ENGLISH = f"{BASE_URL}/en/study-here/admissions/tuition-fees-studies-english"


def _table_fee(cells: list[str]) -> float | None:
    """Строка таблицы — цена по курсам: «13,500 EUR | 13,500 EUR | -». Одно
    число — только если цена на всех курсах одинаковая."""
    values = {float(re.sub(r"\D", "", cell)) for cell in cells if "EUR" in cell}
    return values.pop() if len(values) == 1 else None


def _fees_in_english(page: Page) -> dict[str, float]:
    page.goto(FEES_IN_ENGLISH, wait_until="domcontentloaded")
    rows = page.evaluate(
        """() => [...document.querySelectorAll("table tr")].filter(tr => tr.querySelector("a[href*='/study-programme/']"))
            .map(tr => [tr.querySelector("a[href*='/study-programme/']").href, ...[...tr.cells].slice(1).map(td => td.textContent)])"""
    )
    fees = {href.rstrip("/").rsplit("/", 1)[-1].lower(): _table_fee(cells) for href, *cells in rows}
    if not fees:
        print("rsu: таблица цен английских программ пуста — проверьте страницу")
    return {slug: fee for slug, fee in fees.items() if fee is not None}


def _discover_links(page: Page) -> list[str]:
    hrefs: dict[str, str] = {}
    for listing in LISTING_PAGES:
        page.goto(listing, wait_until="domcontentloaded")
        page.wait_for_timeout(1500)
        links = page.locator('a[href*="/study-programme/"]')
        for i in range(links.count()):
            href = links.nth(i).get_attribute("href")
            if href:
                hrefs[href.rstrip("/").rsplit("/", 1)[-1].lower()] = f"{BASE_URL}{href}"
    return [hrefs[slug] for slug in sorted(hrefs)]


def _no_enrolment(body_text: str) -> bool:
    return re.search(r"No enrolment in this programme", body_text, re.I) is not None


def _scrape_programme(page: Page, url: str) -> ProgrammeDraft | None:
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(600)
    body_text = page.locator("body").inner_text()
    fact = _fact_file(body_text)
    if not fact:
        return None
    if _no_enrolment(body_text):
        print(f"  rsu: набора нет, пропущена — {url}")
        return None

    language_text = (_find(r"Language:\s*([^\n]+)", fact) or "").lower()
    # Нет ни «English», ни «Latvian» — язык пустой, а не «латышский» (до
    # 2026-10-10 подставлялся).
    language = "en" if "english" in language_text else "lv" if "latvian" in language_text else None

    level_line = next(
        (line for line in fact.split("\n") if re.search(r"study programme|bachelor|master|cikla", line, re.I)),
        "",
    )
    location = (_find(r"Study location:\s*([^\n/]+)", fact) or "").strip().lower()
    funding_type, budget_places = _parse_places(fact)

    h1 = page.locator("h1").first
    name = h1.inner_text().strip() if h1.count() > 0 else ""
    # язык — отдельное поле; суффикс "(LV)" в названии дублировал бы его
    name = re.sub(r"\s*\((LV|EN)\)\s*$", "", name)

    return ProgrammeDraft(
        slug=url.rstrip("/").rsplit("/", 1)[-1].lower(),
        name_en=name or None,
        degree_level=_degree_level(level_line),
        language_of_instruction=language,
        study_mode=_parse_study_mode(fact),
        city=CITY_KEYS.get(location, UNIVERSITY.city),
        funding_type=funding_type,
        tuition_fee_amount=_parse_fee(fact),
        budget_places=budget_places,
        duration_years=_parse_duration(fact),
        accreditation_valid_until=_parse_accreditation(fact),
        source_url=url,
    )


def scrape() -> tuple[UniversityDraft, list[ProgrammeDraft]]:
    programmes: list[ProgrammeDraft] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        for url in _discover_links(page):
            programme = _scrape_programme(page, url)
            if programme is not None:
                programmes.append(programme)

        # цена на странице программы важнее; таблица — только где её там нет
        table = _fees_in_english(page)
        for programme in programmes:
            if programme.tuition_fee_amount is None and programme.language_of_instruction == "en":
                programme.tuition_fee_amount = table.get(programme.slug)

        browser.close()

    return UNIVERSITY, programmes
