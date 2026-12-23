"""Ревизия доступа: что видит и может публичный ключ (A01 OWASP).

Публичный ключ лежит в коде сайта, поэтому им может обратиться к базе кто
угодно. Скрипт проходит по всем таблицам и проверяет три вещи:
  1. изменить и удалить публичным ключом нельзя. Запрос идёт с условием на
     несуществующую строку, поэтому данные не пострадают, даже если право есть;
     вставка не пробуется — политик на запись в миграциях нет;
  2. служебные колонки (кто подтвердил, причина спора, копия документа) закрыты;
  3. неподтверждённые латвийские факты не видны (правило 6 CLAUDE.md).

Запускается перед выпуском с компьютера владельца: список таблиц и общее число
строк читает сервисный ключ. Нужны .env.local в корне и pipeline/.env.

  python src/check_public_access.py --selftest
  python src/check_public_access.py
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLOSED_COLUMNS = ("verified_by", "disputed_reason", "source_copy_")
CLOSED_TABLES = ("pipeline_run", "pipeline_health", "verification_queue")
# Здесь пустой verified_at — норма: каталог никто не подтверждает построчно, а
# документы Литвы и Эстонии показываются с пометкой «извлечено автоматически».
UNVERIFIED_IS_PUBLIC = ("programme", "university", "foreign_document_requirement")


def read_env(text: str) -> dict[str, str]:
    lines = [line.strip() for line in text.splitlines() if "=" in line and not line.lstrip().startswith("#")]
    return {key.strip(): value.strip().strip('"') for key, value in (line.split("=", 1) for line in lines)}


def nobody(column: dict) -> str:
    """Значение ключа, которого нет ни у одной строки."""
    kind = column.get("format", "")
    return "00000000-0000-0000-0000-000000000000" if kind == "uuid" else "-1" if "int" in kind else "no-such-row"


def problems(table: str, readable: list[str], write_codes: list[int], visible: int, unverified: int) -> list[str]:
    found = []
    # 401/403 — нет права; 5xx — представление, писать в которое нельзя вообще
    if any(code < 400 for code in write_codes):
        found.append(f"{table}: публичный ключ может писать (ответы {write_codes})")
    opened = [column for column in readable if column.startswith(CLOSED_COLUMNS)]
    if opened:
        found.append(f"{table}: открыты служебные колонки {opened}")
    if table in CLOSED_TABLES and visible:
        found.append(f"{table}: внутренняя таблица видна ({visible} строк)")
    if unverified and table not in UNVERIFIED_IS_PUBLIC:
        found.append(f"{table}: видны неподтверждённые записи ({unverified})")
    return found


def main() -> int:
    site = read_env((ROOT / ".env.local").read_text(encoding="utf-8"))
    pipeline = read_env((ROOT / "pipeline" / ".env").read_text(encoding="utf-8"))
    base = site["NEXT_PUBLIC_SUPABASE_URL"] + "/rest/v1/"
    public, service = site["NEXT_PUBLIC_SUPABASE_ANON_KEY"], pipeline["SUPABASE_SERVICE_ROLE_KEY"]

    def ask(key: str, path: str, method: str = "GET", body: bytes | None = None) -> tuple[int, str, int]:
        headers = {"apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        if method == "GET":
            headers["Prefer"] = "count=exact"
        request = urllib.request.Request(base + path, method=method, data=body, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                total = response.headers.get("Content-Range", "").split("/")[-1]
                return response.status, response.read().decode(), int(total) if total.isdigit() else 0
        except urllib.error.HTTPError as error:
            return error.code, "", 0

    tables = json.loads(ask(service, "")[1])["definitions"]

    def check(table: str) -> tuple[str, list[str]]:
        columns = tables[table]["properties"]
        first = next(iter(columns))
        readable = [name for name in columns if ask(public, f"{table}?select={name}&limit=1")[0] in (200, 206)]
        visible = ask(public, f"{table}?select={readable[0]}&limit=1")[2] if readable else 0
        unverified = 0
        if "verified_at" in readable:
            unverified = ask(public, f"{table}?select={readable[0]}&verified_at=is.null&limit=1")[2]
        target = f"{table}?{first}=eq.{nobody(columns[first])}"
        change = json.dumps({list(columns)[-1]: None}).encode()
        codes = [ask(public, target, "PATCH", change)[0], ask(public, target, "DELETE")[0]]
        total = ask(service, f"{table}?select={first}&limit=1")[2]
        return f"  {table}: видно {visible} из {total}", problems(table, readable, codes, visible, unverified)

    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(check, sorted(tables)))
    for line, _ in results:
        print(line)
    found = [problem for _, items in results for problem in items]
    print(f"\nТаблиц {len(results)}, нарушений {len(found)}")
    for problem in found:
        print(f"  {problem}")
    return 1 if found else 0


def _selftest() -> None:
    assert read_env('# A=1\nB="x=y"\n') == {"B": "x=y"}
    assert nobody({"format": "bigint"}) == "-1" and nobody({"format": "uuid"}).startswith("0000")
    assert problems("formula", ["id", "verified_at"], [401, 401], 5, 0) == []
    assert problems("pipeline_health", [], [500, 500], 0, 0) == []
    assert len(problems("formula", ["verified_by"], [204, 401], 5, 2)) == 3
    assert problems("foreign_document_requirement", ["id"], [401, 401], 285, 206) == []
    assert problems("pipeline_run", ["id"], [401, 401], 3, 0)
    print("selftest: OK")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    if "--selftest" in sys.argv:
        _selftest()
    else:
        sys.exit(main())
