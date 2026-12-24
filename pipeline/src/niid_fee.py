"""Плата за год из поля «Mācību/studiju maksa» в NIID — для программ, у которых
сборщик цену не даёт.

Разбор строже, чем _fee_and_funding в sources/via.py: число возвращается,
только если для языка и формы программы остаётся ровно одна цена. Цена за
семестр умножается на два. Пусто (None) — когда одно число обмануло бы:
диапазон, цена только для своих выпускников или только на местах с доплатой
вуза, разные цены у подпрограмм, обязательная доплата сверху, цена за месяц.

  python src/niid_fee.py --selftest
"""

from __future__ import annotations

import re
import sys

from sources.via import _priced_parts, _text_for_language

# Сборщики, которые цену не дают никогда: её каждый месяц обновляет
# enrich_niid_details.py. У остальных цена из NIID только заполняет пустое место.
FEE_FROM_NIID = (
    "sources.du", "sources.lka", "sources.lma", "sources.rai", "sources.tsi", "sources.bsa", "sources.eka",
    "sources.niid_universities:lbtu", "sources.niid_colleges:alberta", "sources.niid_colleges:bvk",
    "sources.niid_colleges:gfk", "sources.niid_colleges:malnavas-koledza",
)

_AMOUNT = re.compile(r"(\d{1,3}(?:[ \u00a0]\d{3})+|\d+)\s*EUR\s*(gadā|semestrī)")
_NOT_FOR_EVERYONE = re.compile(r"absolvent|līdzfinans|personām", re.I)
_ONE_NUMBER_MISLEADS = re.compile(r"\bno \d[\d \u00a0]* līdz \d|specializācij|apakšprogramm", re.I)
_MODES = {
    "full_time": re.compile(r"(?<!ne)pilna\s*(?:/|laika)|\bdienas\b", re.I),
    "part_time": re.compile(r"nepilna|vakara|neklātien", re.I),
    "distance": re.compile(r"tālmācīb|e-studij|kombinēt", re.I),
}


def _parts(text: str) -> list[str]:
    # «Maksājot katru semestri: 1180 EUR (pilna laika); …» — как пишет BSA
    if by_semester := re.search(r"katru semestri:(.*?)(?:Maksājot|$)", text):
        text = by_semester.group(1).replace("EUR", "EUR semestrī")
    # «2500 EUR gadā (2000 EUR gadā RAI absolventiem)» — вторая цена не для всех
    text = re.sub(r"\([^()]*EUR[^()]*absolvent[^()]*\)", " ", text)
    # «4000 EUR gadā vai 2500 EUR gadā …», «… klātienē) 2500 EUR gadā …»
    text = re.sub(r"(?:\svai|(?<=\)))\s(?=\d[\d \u00a0]*EUR)", "; ", text)
    return _priced_parts(text)


def yearly_fee(text: str, language: str | None, study_mode: str | None) -> float | None:
    text = re.sub(r"\s+", " ", text)
    if _ONE_NUMBER_MISLEADS.search(text):
        return None
    amounts: set[float] = set()
    for part in _parts(_text_for_language(text, language) if language else text):
        match = _AMOUNT.search(part)
        if not match or _NOT_FOR_EVERYONE.search(part):
            continue
        named = [mode for mode, words in _MODES.items() if words.search(part)]
        if named and study_mode not in named:
            continue
        if "papildus maksa" in part.lower():
            return None
        amounts.add(float(re.sub(r"\D", "", match.group(1))) * (2 if match.group(2) == "semestrī" else 1))
    return amounts.pop() if len(amounts) == 1 else None


def _selftest() -> None:
    def fee(text: str, mode: str = "full_time", language: str = "lv") -> float | None:
        return yearly_fee(text + " (2026./27.)", language, mode)

    assert fee("Valsts budžets vai par maksu: 5000 EUR gadā") == 5000
    assert fee("Valsts budžets vai par maksu: 10 085 EUR gadā") == 10085
    assert fee("Budžets vai maksas: 1200 EUR semestrī (pilna laika); 900 EUR semestrī (nepilna laika)") == 2400
    assert fee("Budžets vai maksas: 1200 EUR semestrī (pilna laika); 900 EUR semestrī (nepilna laika)", "part_time") == 1800
    assert fee("1700 EUR semestrī (pilna / nepilna laika studijas), 1400 EUR semestrī (tālmācība)") == 3400
    assert fee("Pilna/ nepilna laika klātiene - 2700 EUR gadā. Tālmācība - 2500 EUR gadā", "part_time") == 2700
    assert fee("2700 EUR gadā (pilna/nepilna laika klātienē) 2500 EUR gadā (tālmācība)") == 2700
    assert fee("Budžets vai maksas: 6500 EUR gadā, vai 3900 EUR gadā līdzfinansētajās studiju vietās (pilna laika); 3500 EUR gadā (nepilna laika)") == 6500
    assert fee("Budžets vai maksas: 4000 EUR gadā vai 2500 EUR gadā (līdzfinansētās studiju vietas)") == 4000
    rai = "2500 EUR gadā (2000 EUR gadā RAI absolventiem) - studijas latviešu valodā; 3000 EUR gadā (2500 EUR gadā RAI absolventiem) - studijas angļu valodā"
    assert (fee(rai), fee(rai, language="en")) == (2500, 3000)
    bsa = "Maksājot katru mēnesi: 255 EUR (pilna laika); 220 EUR (nepilna laika). Maksājot katru semestri: 1180 EUR (pilna laika); 1000 EUR (nepilna laika). Maksājot uzreiz par gadu (-10%): 2125 EUR (pilna laika)"
    assert fee(bsa) == 2360
    # одно число обмануло бы — пусто
    for unclear in (
        "Valsts budžets vai par maksu: no 4400 līdz 12 000 EUR gadā (saskaņā ar individuālo izdevumu tāmi)",
        "EKrA absolventiem - 2500 EUR gadā (250 EUR mēnesī)",
        "Budžets vai maksas: 2000 EUR gadā līdzfinansētajās studiju vietās",
        "2800 EUR gadā (pilna laika studijas latviešu valodā + Papildus maksa par PPL un CPL/ATPL licences iegūšanu)",
        "Apakšprogrammā Bioloģija - 2700 EUR gadā; Apakšprogrammā Biomedicīna - 3500 EUR gadā",
        "145 EUR mēnesī. Atlaides skat.koledžas mājaslapā",
        "1125 EUR semestrī (nepilna laika)",
        "Budžets vai par maksu (tiks precizēta)",
        "2000 EUR gadā; 2600 EUR gadā",
    ):
        assert fee(unclear) is None, unclear
    print("selftest: OK")


if __name__ == "__main__":
    _selftest() if "--selftest" in sys.argv else print(__doc__)
