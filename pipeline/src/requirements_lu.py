"""Требования к экзаменам ЛУ — отдельно от формулы (план 2026-09-21,
неделя 4/5, пункт 02). Тот же документ, что и formulas_lu.py
(`docs/source-documents/lu/uzn-prasibas-pamat-2026-27.pdf`), но другой,
более бедный вопрос: не "с каким весом считать баллы", а "какие экзамены
вообще нужны". Это позволяет разобрать БОЛЬШЕ блоков, чем formulas_lu.py:

- "CE fizikā vai CE ķīmijā, vai CE bioloģijā" как ФОРМУЛА не разбирается
  (неясно, брать лучший из трёх или суммировать), а как ТРЕБОВАНИЕ —
  однозначно: нужен хотя бы один из трёх. Записывается одной
  альтернативной группой (formula_drafts.RequirementGroup ниже).
- подпрограммы с разными весами (Filoloģija, Skolotājs) для формулы не
  годятся (программа в каталоге одна, веса разные), а для требований —
  годятся, ЕСЛИ им нужен один и тот же набор предметов: тогда неважно,
  какая подпрограмма конкретно, предметы одни и те же.

Не разбирается по-прежнему:
- "1.a"/"1.b" (Fizika, Ķīmija): физика в 1.a — необязательна ("ja nav CE
  fizikā, tad 0"), в 1.b — обязательна. Это разное ТРЕБОВАНИЕ, не просто
  разный вес, выбрать самим — соврать;
- подпрограммы, где предметы всё же различаются (не только веса);
- удалённые документом блоки (те же 2.2.3).

Как и formulas_lu.py: ничего не додумывает, дословный текст блока — в
source_excerpt, протокол источника обязателен для подтверждения.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from formula_drafts import FOREIGN_LANGUAGE_CHOICE, DocumentMeta, RequirementDraft, write_requirement_drafts
from formulas_lu import (
    CE_SUBJECTS,
    LANGUAGE_SLOT,
    EDITIONS,
    NUMBERS_RE,
    Edition,
    _ce_phrase_parts,
    _find_v1_texts,
    _normalize,
    load_text,
    parse_document,
    split_terms,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass
class ParsedRequirement:
    block: str
    doc_name: str
    excerpt: str
    slugs: list[str]
    # список альтернативных групп: каждая группа — список кодов предметов,
    # "нужен хотя бы один из них" (группа из одного предмета — обязателен сам)
    groups: list[list[str]] = field(default_factory=list)
    note: str | None = None


def _classify_for_requirement(description: str) -> list[str] | None:
    """Список кодов предметов (альтернативная группа) для CE-слагаемого,
    None — если слагаемое не про конкретный CE-предмет (среднее по всем CE,
    вступительное испытание, оценка аттестата — их не требуем как экзамен),
    не распознана структура «CE ... procentos», или предмет не распознан
    (лучше пропустить программу, чем ошибиться). Разбор фразы — общий с
    formulas_lu.py (_ce_phrase_parts): здесь та же грамматика, только
    политика мягче — альтернатива между РАЗНЫМИ предметами (не только
    языковой слот) не отбрасывается, а становится группой."""
    parts = _ce_phrase_parts(_normalize(description))
    if parts is None:
        return None
    if set(parts) <= LANGUAGE_SLOT and "angļu valodā" in parts:
        # выбор языка («angļu vai franču, vai vācu») — группа; только
        # английский — английский
        return list(FOREIGN_LANGUAGE_CHOICE) if "vācu valodā" in parts else ["english"]
    codes = [CE_SUBJECTS.get(p) for p in parts]
    if any(code is None for code in codes):
        return None  # неизвестный предмет — не рискуем
    return codes


def _groups_from_text(formula_text: str) -> list[list[str]]:
    groups: list[list[str]] = []
    for piece in split_terms(formula_text):
        # «ja nav CE …, tad 0» — без этого экзамена поступить можно, слагаемое
        # просто даёт 0 (так же считает formulas_lu.py: optional). Требованием
        # оно не становится; до 2026-10-18 становилось — 9 программ ЛУ
        # требовали лишний экзамен (сверка с подтверждёнными формулами).
        if "tad 0" in piece:
            continue
        numbers = NUMBERS_RE.search(piece)
        if not numbers:
            continue
        codes = _classify_for_requirement(piece[: numbers.start()])
        if codes:
            groups.append(codes)
    return groups


def extract_requirements(block_text: str) -> tuple[list[list[str]] | None, str | None]:
    texts, note = _find_v1_texts(block_text)
    if note:
        return None, note

    variants = [_groups_from_text(text) for text in texts]
    # подпрограммы (несколько текстов): требования годятся, только если
    # набор предметов одинаковый — веса могут отличаться, это требований
    # не касается
    signatures = {frozenset(frozenset(g) for g in variant) for variant in variants}
    if len(signatures) > 1:
        return None, f"{len(texts)} формул (подпрограммы) требуют разных предметов — в каталоге программа одна"
    if not variants[0]:
        return None, "в формуле нет ни одного распознанного CE-предмета"
    return variants[0], None


def parse_all(text: str) -> list[ParsedRequirement]:
    programmes = parse_document(text)
    out = []
    for p in programmes:
        if p.deleted or not p.slugs:
            continue
        groups, note = extract_requirements(p.excerpt)
        out.append(ParsedRequirement(block=p.block, doc_name=p.doc_name, excerpt=p.excerpt, slugs=p.slugs, groups=groups or [], note=note))
    return out


def report(items: list[ParsedRequirement]) -> None:
    ok = [item for item in items if item.note is None]
    print(f"программ с распознанными требованиями: {len(ok)} из {len(items)} (с соответствием слагу в каталоге)")
    for item in items:
        if item.note:
            print(f"  [{item.block}] «{item.doc_name}»: {item.note}")


def seed(items: list[ParsedRequirement], apply: bool, edition: Edition = EDITIONS[2026]) -> None:
    """Реквизиты документа — те же, что у формул (formulas_lu.EDITIONS):
    требования и формулы ЛУ берутся из одного документа."""
    ready = [item for item in items if item.note is None]
    drafts = [
        RequirementDraft(block=f"LU {item.block}", slugs=item.slugs, groups=item.groups, excerpt=item.excerpt)
        for item in ready
    ]
    protocol = {}
    if apply:
        from seed_formulas import source_protocol

        protocol = source_protocol(
            number=edition.protocol_number,
            doc_date=edition.protocol_date,
            copy_path=edition.copy_path,
            fetched_on=edition.fetched_on,
        )
    # Подтверждённые наборы write_requirement_drafts не трогает: перевод на
    # документ нового года — только по решению владельца (как у PSMK, RISEBA).
    write_requirement_drafts(
        DocumentMeta("lu", edition.source_url, edition.source_doc, edition.valid_from, protocol), drafts, apply
    )


def selftest() -> None:
    # LU "Ārstniecība" (2.7.2): альтернатива физика/химия/биология —
    # формула не разбирается (formulas_lu.py), требование — разбирается
    block = (
        "2.7.2. Ārstniecība – otrā cikla profesionālās augstākās izglītības studiju programma pilna laika "
        "klātienes studijām: \n"
        "• studiju valoda: latviešu; \n"
        "• vērtējuma aprēķināšanas formulas 1. variants vasaras uzņemšanā : CE latviešu valodā "
        "kopvērtējums procentos (1 x 100 = 100) + CE angļu valodā vai CE franču valodā, vai CE vācu valodā "
        "kopvērtējums procentos (1 x 100 = 100) + CE matemātikā kopvērtējums procentos (1 x 100 = 100) + "
        "CE fizikā vai CE ķīmijā, vai CE bioloģijā kopvērtējums procentos (6 x 100 = 600) + CE kopvērtējumu "
        "vidējais vērtējums procentos, kuru aprēķina no personas nokārtotajiem CE visos mācību priekšmetos "
        "(1 x 100 = 100); \n"
        "• vērtējuma aprēķināšanas formulas 2. variants vasaras uzņemšanā : vidējās izglītības ...;"
    )
    groups, note = extract_requirements(block)
    assert note is None, note
    assert groups is not None
    assert ["latvian"] in groups
    assert FOREIGN_LANGUAGE_CHOICE in groups
    assert ["mathematics"] in groups
    assert ["physics", "chemistry", "biology"] in groups
    assert len(groups) == 4, groups

    # «ja nav CE sociālajās zinātnēs, tad 0» — надбавка, а не требование
    sociology_block = (
        "2.1.15. Socioloģija – akadēmiskā bakalaura studiju programma pilna laika klātienes studijām: \n"
        "• vērtējuma aprēķināšanas formulas 1. variants vasaras uzņemšanā : CE latviešu valodā "
        "kopvērtējums procentos (3,5 x 100 = 350) + CE angļu valodā vai CE franču valodā, vai CE vācu valodā "
        "kopvērtējums procentos (3,5 x 100 = 350) + CE matemātikā kopvērtējums procentos (2 x 100 = 200) + "
        "CE sociālajās zinātnēs procentos ((1 x 100 = 100), ja nav CE sociālajās zinātnēs, tad 0); \n"
        "• vērtējuma aprēķināšanas formulas 2. variants vasaras uzņemšanā : vidējās izglītības ...;"
    )
    groups_soc, note_soc = extract_requirements(sociology_block)
    assert note_soc is None, note_soc
    assert sorted(groups_soc or []) == [FOREIGN_LANGUAGE_CHOICE, ["latvian"], ["mathematics"]], groups_soc

    # 1.a/1.b — по-прежнему не берём
    fizika_block = (
        "2.2.4. Fizika – akadēmiskā bakalaura studiju programma pilna laika klātienes studijām: \n"
        "• vērtējuma aprēķināšanas formulas 1.a variants vasaras uzņemšanā : CE matemātikā kopvērtējums "
        "procentos (7,5 x 100 = 750);\n"
        "• vērtējuma aprēķināšanas formulas 1.b variants vasaras uzņemšanā : CE fizikā kopvērtējums "
        "procentos (8 x 100 = 800);"
    )
    groups2, note2 = extract_requirements(fizika_block)
    assert groups2 is None and note2 is not None

    print("самотест пройден")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    if "--selftest" in sys.argv:
        selftest()
    else:
        # --year 2027 — правила 2027/28; без флага — 2026/27, как раньше.
        year = int(sys.argv[sys.argv.index("--year") + 1]) if "--year" in sys.argv else 2026
        edition = EDITIONS[year]
        print(f"редакция {year}/{year + 1 - 2000}: {edition.copy_path}")
        parsed = parse_all(load_text(REPO_ROOT / edition.copy_path))
        report(parsed)
        seed(parsed, apply="--apply" in sys.argv, edition=edition)
