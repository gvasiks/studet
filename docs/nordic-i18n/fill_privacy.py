"""Fill the privacy policy of a Lithuanian or Estonian draft from the Latvian draft in the same language.

Usage: python docs/nordic-i18n/fill_privacy.py <language>   (for example: sv)
The three policies differ only in the sections "survey", "minors" and "rights". A new draft holds just
the paragraphs that differ, under privacy.replace (null = keep the Latvian draft's paragraph); this
script puts the full policy in their place. A draft that is already filled is left alone.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
SITE = HERE.parent.parent / "src" / "i18n" / "dictionaries"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    language = sys.argv[1]
    base = load(HERE / f"{language}-lv.json")["privacy"]
    english = {s["id"]: s for s in load(SITE / "en.json")["privacy"]["sections"]}
    for country in ("lt", "ee"):
        path = HERE / f"{language}-{country}.json"
        if not path.exists():
            continue
        draft = load(path)
        privacy = draft["privacy"]
        if "replace" not in privacy:
            continue
        replace = privacy.pop("replace")
        # Same premise in the English originals: every other section must be identical.
        for section in load(SITE / f"en-{country}.json")["privacy"]["sections"]:
            old = english[section["id"]]
            changed = section["title"] != old["title"] or len(section["body"]) != len(old["body"])
            lines = replace.get(section["id"], [None] * len(section["body"]))
            if changed or len(lines) != len(old["body"]):
                sys.exit(f"{country} {section['id']}: structure differs from Latvia")
            for new, before, line in zip(section["body"], old["body"], lines):
                if (new != before) != (line is not None):
                    sys.exit(f"{country} {section['id']}: differs from Latvia in another place: {new[:60]}")
        sections = []
        for section in base["sections"]:
            lines = replace.get(section["id"], [None] * len(section["body"]))
            body = [line or kept for line, kept in zip(lines, section["body"])]
            sections.append({**section, "body": body})
        draft["privacy"] = {**base, **privacy, "sections": sections}
        path.write_text(json.dumps(draft, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print("filled", path.name)


if __name__ == "__main__":
    main()
