"""Compare a translation draft with its source dictionary.

Usage: python docs/nordic-i18n/check.py <draft.json> <source.json> [<keys.json>]
Texts are compared with <source.json>; the set of keys with <keys.json> when it is given
(sv-lv.json is translated from en.json but has the same keys as et-lv.json).
<source.json> may be two files joined by "+": en.json+en-lt.json is what the site shows on /en-lt.
Reports missing and extra keys, and strings whose placeholders, links, ids or numbers differ.
"""
import json
import re
import sys


def flat(node, path=""):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from flat(value, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        yield path + "[]", str(len(node))
        for i, value in enumerate(node):
            yield from flat(value, f"{path}[{i}]")
    else:
        yield path, node


def merge(base, override):
    if isinstance(base, dict) and isinstance(override, dict):
        return {**base, **{k: merge(base.get(k), v) for k, v in override.items()}}
    return override


def load(names):
    result = {}
    for name in names.split("+"):
        with open(name, encoding="utf-8") as file:
            result = merge(result, json.load(file))
    return dict(flat(result))


def numbers(text):
    # Digit groups only: "46(5)" and "46.5", "1.00" and "1,00" count as the same.
    return sorted(re.findall(r"\d+", text))


def main():
    draft, source = load(sys.argv[1]), load(sys.argv[2])
    expected = load(sys.argv[3]) if len(sys.argv) > 3 else source
    serious = 0
    # Long sections live in a country's own file, so only sections the draft has are compared.
    sections = {key.split(".")[0] for key in draft}
    missing_sections = sorted({key.split(".")[0] for key in expected} - sections)
    print("sections not in draft:", ", ".join(missing_sections) or "none")
    for key in expected:
        if key.split(".")[0] in sections and key not in draft:
            print("MISSING", key)
            serious += 1
    for key, text in draft.items():
        if key not in source:
            print("EXTRA", key)
            serious += 1
            continue
        original = source[key]
        same = key.endswith(("[]", ".id", ".url", "Url"))
        if same and text != original:
            print("DIFFERENT", key, "|", original, "|", text)
            serious += 1
        if sorted(re.findall(r"\{\w+\}", text)) != sorted(re.findall(r"\{\w+\}", original)):
            print("PLACEHOLDER", key)
            serious += 1
        if text.startswith("- ") != original.startswith("- "):
            print("LIST MARKER", key)
            serious += 1
        if numbers(text) != numbers(original):
            print("numbers", key, "|", numbers(original), "|", numbers(text))
    print("strings:", len(draft), "serious:", serious)
    return 1 if serious else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
