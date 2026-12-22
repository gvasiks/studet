"""Copy Latvia's short strings from <language>.json into <language>-lv.json.

Usage: python docs/nordic-i18n/fill_country.py <language>   (for example: da)
The keys are those of et-lv.json: what the site says differently for Latvia. Long sections that
the draft already has are kept. Running it again changes nothing.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
SITE = HERE.parent.parent / "src" / "i18n" / "dictionaries"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def pick(model, base):
    return {k: pick(v, base[k]) if isinstance(v, dict) else base[k] for k, v in model.items()}


def main():
    language = sys.argv[1]
    base = load(HERE / f"{language}.json")
    path = HERE / f"{language}-lv.json"
    draft = load(path)
    model = load(SITE / "et-lv.json")
    extra = set(draft) - set(model)
    if extra:
        sys.exit(f"sections unknown to et-lv.json: {extra}")
    result = {k: draft[k] if k in draft else pick(v, base[k]) for k, v in model.items()}
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
