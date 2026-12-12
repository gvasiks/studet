"""Формулы РТУ 2027/28 (Senāta 23.11.2026. protokollēmums Nr. 707, раздел 31–32).

До 2027/28 правила РТУ называли в формуле направления, а не программы. Теперь
под каждой формулой — названия программ, поэтому привязка к каталогу — таблица
BLOCKS ниже (названия сверены с каталогом 2026-12-12; программа есть в двух
городах — берётся город раздела: Liepājas akadēmija, Rēzeknes akadēmija, Rīga).
Коэффициенты CE читаются из текста документа, а не выписаны руками: самотест
напомнит, если текст изменится.

Две группы:
- без физики и химии — пишутся черновиками;
- «CE procentu kopvērtējumu fizikā un/vai ķīmijā reizina ar koeficientu 1,00» —
  документ не говорит, что считать, если сданы оба: лучший или сумму. Пока РТУ
  не ответит (docs/checks/ADMISSION-COMMITTEE-QUESTIONS.md), такие блоки только
  перечисляются. Привязка программ для них готова.

Не моделируется (перечислено в таблице на подтверждение): доплаты за олимпиады
и профильное среднее образование, пороги по аттестату и испытанию. Нет формулы у
Ugunsdrošība un civilā aizsardzība и Robežapsardze (конкурс по диплому).

  python src/formulas_rtu.py --selftest
  python src/formulas_rtu.py            # разобрать и показать
  python src/formulas_rtu.py --apply    # записать черновики
"""

from __future__ import annotations

import html
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from formula_drafts import FOREIGN_LANGUAGE_ALTERNATIVES, DocumentMeta, Draft, ParsedTerm, write_drafts

REPO_ROOT = Path(__file__).resolve().parents[2]
COPY_PATH = "docs/source-documents/rtu/uznemsanas-noteikumi-pamatstudijas-2027-28.html"
SOURCE_URL = (
    "https://www.rtu.lv/lv/studijas/uznemsana/uznemsanas-noteikumi/uznemsanas-noteikumi-pamatstudijas"
)
SOURCE_DOC = (
    "Uzņemšanas noteikumi īsā cikla profesionālās augstākās izglītības un pirmā cikla augstākās izglītības "
    "studiju programmās 2027./2028. studiju gadā, {point} punkts (RTU Senāta 23.11.2026. sēdes protokollēmums Nr. 707)"
)
VALID_FROM = date(2026, 11, 23)

SUBJECTS = {
    "matemātikā": "mathematics",
    "latviešu valodā": "latvian",
    "svešvalodā": "english",
    "bioloģijā": "biology",
}
SCIENCE = "fizikā un/vai ķīmijā"
CE_RE = re.compile(r"CE procentu kopvērtējumu ([^;:]+?) reizina ar koeficientu (\d+,\d+)")
AVERAGE_RE = re.compile(r"visu nokārtoto CE procentu kopvērtējuma vidējo vērtējumu reizina ar koeficientu (\d+,\d+)")


@dataclass
class Block:
    heading: str  # начало абзаца-заголовка, дословно
    slugs: list[str]
    # слагаемые помимо CE и цитата, на которой они стоят
    extras: list[tuple[str, str, float, str]] = field(default_factory=list)
    optional: tuple[str, ...] = ()


_TEACHER_EXTRAS = [
    ("certificate", "average", 7.5, "Vidējās atzīmes koeficients ir 7,5"),
    ("entrance_exam", "grade10", 15.0, "iestājpārbaudījuma atzīme, kuru summē, reizinot ar koeficientu 15."),
]
_DRAWING = [("entrance_exam", "grade10", 15.0, "iestājpārbaudījuma atzīme, kuru summē, reizinot ar koeficientu 15")]

BLOCKS = [
    Block("31.1.1.", ["aba-01t00", "wch-01t00"], _DRAWING),
    Block("31.2.1.", ["mbs-31000", "mbm-31000", "mca-31000", "bce-31000", "mcn-31000", "mcf-31000",
                      "mce-31000-riga", "bcs-31000", "bct-31000"]),
    Block("31.2.2.", ["mcw-31000", "bcb-31000"]),
    Block("31.2.3.", ["mcx-31000"], _DRAWING),
    Block("31.2.4.", ["icn-31000", "ikn-31000"]),
    Block("31.3.1.", ["eca-33000", "dcm-33000", "ecv-33000", "dbd-33000-riga", "dbi-33000", "ebg-33000", "dbg-33000"]),
    Block("31.3.2.", ["dbr-33000", "eco-33000-riga", "ecs-33000", "ecr-33000"]),
    Block("31.3.3.", ["hcf-33000"]),
    Block("31.4.1.", ["kbm-32000", "wbn-32000", "ebi-32000"]),
    Block("31.5.1.", ["ico-22000", "icm-22000", "ich-22000", "icu-22000-riga", "icl-22000", "ick-22000",
                      "ckg-22000", "iku-22000"]),
    Block("31.6.1.", ["dbd-33000-liepaja", "mce-31000-liepaja"]),
    Block("31.6.2.", ["hbm"], [("entrance_exam", "grade10", 100.0, "Atzīmes koeficients ir 100")]),
    Block("31.6.3.", ["hbe"]),
    # нумерация документа: 42.6.3 и 42.6.7 стоят внутри 31.6 (Liepājas akadēmija)
    Block("42.6.3.", ["icu-22000-liepaja"]),
    Block("31.6.4.", ["gcl"],
          [("entrance_exam", "grade10", 7.5, "iestājpārbaudījuma atzīme, kuru summē, reizinot ar koeficientu 7,5")],
          # CE по биологии — «Priekšrocības», не условие допуска
          optional=("biology",)),
    Block("31.6.5.", ["gkp-0l000-liepaja", "gct-0r000-liepaja", "gcs-0l000-liepaja", "gss-0l000-liepaja"],
          _TEACHER_EXTRAS),
    Block("42.6.7.", ["scd-0l000-liepaja"],
          [("entrance_exam", "grade10", 5.5, "iestājpārbaudījuma atzīme, kuru summē, reizinot ar koeficientu 5,5")]),
    Block("31.7.1.", ["dbd-33000-rezekne", "jba-0r000", "mce-31000-rezekne", "bkb-31000-rezekne", "ikg-0r000"]),
    Block("31.7.2.", ["gkp-0l000-rezekne", "gct-0r000-rezekne", "gcs-0l000-rezekne", "gcu-0r000"], _TEACHER_EXTRAS),
    Block("32. “Dizaina", ["wcu-0r000"]),
    Block("32.1.1.", ["pkr-0r000"]),
    Block("32.1.2.", ["lbt-0r000"]),
    Block("32.1.3.", ["scd-0l000-rezekne"], [("entrance_exam", "grade10", 5.5, "Vērtējuma koeficients ir 5,5")]),
    Block("32.2.1.", ["ibx-02c60", "dbt-02c60"], [
        ("entrance_exam", "english_test", 0.25, "Angļu valodas zināšanu pārbaudes rezultātu reizina ar koeficientu 0,25"),
        ("entrance_exam", "interview", 0.25, "strukturētās intervijas rezultātu reizina ar koeficientu 0,25"),
        ("entrance_exam", "math_test", 0.25, "matemātikas iestājpārbaudījuma kopvērtējumu reizina ar koeficientu 0,25"),
    ]),
    Block("32.3.1.", ["uce-0j000-riga", "ucn-0j000-riga", "ucz-0j000-riga"]),
]


def load_lines() -> list[str]:
    text = (REPO_ROOT / COPY_PATH).read_text(encoding="utf-8")
    text = re.sub(r"<(script|style)\b.*?</\1>", "", text, flags=re.S)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"</(p|li|h\d|div|tr|ul|ol)>|<br ?/?>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return [line for raw in text.split("\n") if (line := re.sub(r"\s+", " ", raw).strip())]


def block_text(lines: list[str], heading: str) -> str:
    """Заголовок блока и его пункты «· …» до следующего заголовка."""
    starts = [i for i, line in enumerate(lines) if line.startswith(heading)]
    # один и тот же номер встречается в хвосте страницы (остаток старой
    # редакции, «31.4.1. «Sociālais darbinieks»») — блок новой редакции первый
    start = next(i for i in starts if lines[i + 1].startswith("·"))
    end = start + 1
    while end < len(lines) and lines[end].startswith("·"):
        end += 1
    return "\n".join(lines[start:end])


def _number(text: str) -> float:
    return float(text.replace(",", "."))


def parse_block(text: str, block: Block) -> tuple[list[ParsedTerm], bool]:
    """(слагаемые, есть ли «физика и/или химия»)."""
    terms: list[ParsedTerm] = []
    science = False
    for phrase, coefficient in CE_RE.findall(text):
        if phrase == SCIENCE:
            science = True
            continue
        if phrase == "latviešu valodā un svešvalodā (angļu vai vācu)":
            terms.append(ParsedTerm("ce", "latvian", _number(coefficient)))
            terms.append(ParsedTerm("ce", "english", _number(coefficient), alternatives=["german"]))
            continue
        subject = SUBJECTS[phrase]  # незнакомая фраза — сбой, а не пропуск
        alternatives = list(FOREIGN_LANGUAGE_ALTERNATIVES) if subject == "english" else []
        terms.append(ParsedTerm("ce", subject, _number(coefficient), subject in block.optional, alternatives))
    for kind, label, coefficient, quote in block.extras:
        if quote not in text:
            raise ValueError(f"{block.heading}: в документе нет «{quote}»")
        terms.append(ParsedTerm(kind, label, coefficient))
    average = AVERAGE_RE.findall(text)
    if len(average) != 1:
        raise ValueError(f"{block.heading}: среднее по CE найдено {len(average)} раз")
    terms.append(ParsedTerm("ce_average", None, _number(average[0])))
    return terms, science


def parse_all() -> list[tuple[Block, str, list[ParsedTerm], bool]]:
    lines = load_lines()
    result = []
    for block in BLOCKS:
        text = block_text(lines, block.heading)
        result.append((block, text, *parse_block(text, block)))
    return result


def selftest() -> None:
    parsed = parse_all()
    slugs = [slug for block, *_ in parsed for slug in block.slugs]
    assert len(slugs) == len(set(slugs)), "программа попала в два блока"
    by_heading = {block.heading: (terms, science) for block, _, terms, science in parsed}

    def terms(heading: str) -> set[tuple]:
        return {(t.kind, t.subject, t.coefficient) for t in by_heading[heading][0]}

    assert terms("32.1.2.") == {
        ("ce", "mathematics", 1.0), ("ce", "latvian", 1.0), ("ce", "english", 1.0), ("ce_average", None, 0.5),
    }
    assert terms("31.6.3.") == {
        ("ce", "mathematics", 1.0), ("ce", "latvian", 2.0), ("ce", "english", 2.0), ("ce_average", None, 0.05),
    }
    biology = next(t for t in by_heading["31.6.4."][0] if t.subject == "biology")
    assert biology.optional and biology.coefficient == 0.75
    # заголовок, за которым нет пунктов «·», — не блок
    assert block_text(["31.4.1. старое", "1) текст", "31.4.1. новое", "· A", "· B", "31.5."], "31.4.1.").endswith("· B")
    assert sum(science for *_, science in parsed) == 14
    assert not any(by_heading[h][1] for h in ("31.6.2.", "31.6.5.", "31.7.2.", "32. “Dizaina", "32.2.1."))
    print("самотест пройден")


def main() -> None:
    parsed = parse_all()
    waiting = [item for item in parsed if item[3]]
    ready = [item for item in parsed if not item[3]]
    for block, _, terms, _ in ready:
        print(block.heading, ", ".join(block.slugs))
        print("   ", " + ".join(f"{t.subject or t.kind}×{t.coefficient:g}{'?' if t.optional else ''}" for t in terms))
    print(f"\nждут ответа РТУ про «{SCIENCE}»: {sum(len(b.slugs) for b, *_ in waiting)} программ")
    for block, *_ in waiting:
        print("   ", block.heading, ", ".join(block.slugs))

    apply = "--apply" in sys.argv
    protocol = {}
    if apply:
        from seed_formulas import source_protocol

        protocol = source_protocol(
            number="707", doc_date=VALID_FROM, copy_path=COPY_PATH, fetched_on=date(2026, 12, 12)
        )
    for block, text, terms, _ in ready:
        point = re.match(r"[\d.]+", block.heading).group(0)  # type: ignore[union-attr]
        meta = DocumentMeta("rtu", SOURCE_URL, SOURCE_DOC.format(point=point), VALID_FROM, protocol)
        if apply:
            # прошлогодние формулы (2 у Rīgas Biznesa skola) действуют до подтверждения новых
            write_drafts(meta, [Draft(block.heading, block.slugs, terms, text)], True, supersede_older=False)
    if not apply:
        print("\nсухой прогон; для записи запустите с --apply")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    selftest() if "--selftest" in sys.argv else main()
