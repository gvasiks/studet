import { describe, expect, it } from "vitest";
import { PAGE_ROWS, readAllRows, readAllRowsFor } from "./paging";

// как отвечает база: только строки из запрошенного диапазона
const table = (size: number) => {
  const rows = Array.from({ length: size }, (_, i) => i);
  return (from: number, to: number) => Promise.resolve({ data: rows.slice(from, to + 1), error: null });
};

describe("readAllRows", () => {
  it("дочитывает всё, что не влезло в первую тысячу", async () => {
    for (const size of [0, 1, PAGE_ROWS, PAGE_ROWS + 1, 2 * PAGE_ROWS + 5]) {
      expect((await readAllRows(table(size))).length).toBe(size);
    }
  });

  it("ошибку базы не проглатывает", async () => {
    await expect(readAllRows(() => Promise.resolve({ data: null, error: new Error("нет связи") }))).rejects.toThrow(
      "нет связи",
    );
  });
});

describe("readAllRowsFor", () => {
  it("режет длинный список и не теряет значения", async () => {
    const ids = Array.from({ length: 250 }, (_, i) => String(i));
    const sizes: number[] = [];
    const rows = await readAllRowsFor(ids, (part) => {
      sizes.push(part.length);
      return Promise.resolve({ data: part, error: null });
    });
    expect(rows).toEqual(ids);
    expect(sizes).toEqual([100, 100, 50]);
  });

  it("пустой список — без запросов", async () => {
    const page = () => Promise.reject(new Error("запроса быть не должно"));
    expect(await readAllRowsFor([], page)).toEqual([]);
  });
});
