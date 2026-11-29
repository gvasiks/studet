// База отдаёт за один запрос не больше 1000 строк и об обрезанном хвосте
// молчит: ни ошибки, ни признака. Всё, что может перерасти этот предел,
// читается через readAllRows (ревью 2026-11-29: в /match формула без
// дочитанных слагаемых показала бы балл 0,00).
export const PAGE_ROWS = 1000;

// Список значений .in() уходит в адрес запроса — длинный список адрес не вмещает.
const VALUES_PER_REQUEST = 100;

type Page<Row> = PromiseLike<{ data: Row[] | null; error: unknown }>;

/** `page` обязан задавать однозначный порядок (последним ключом — id): иначе
 * строка на границе страниц попадёт в обе или ни в одну. */
export async function readAllRows<Row>(page: (from: number, to: number) => Page<Row>): Promise<Row[]> {
  const rows: Row[] = [];
  for (let from = 0; ; from += PAGE_ROWS) {
    const { data, error } = await page(from, from + PAGE_ROWS - 1);
    if (error) throw error;
    rows.push(...(data ?? []));
    if ((data?.length ?? 0) < PAGE_ROWS) return rows;
  }
}

/** То же для отбора по длинному списку значений: список режется на части. */
export async function readAllRowsFor<Row>(
  values: string[],
  page: (part: string[], from: number, to: number) => Page<Row>,
): Promise<Row[]> {
  const parts: string[][] = [];
  for (let i = 0; i < values.length; i += VALUES_PER_REQUEST) parts.push(values.slice(i, i + VALUES_PER_REQUEST));
  const results = await Promise.all(parts.map((part) => readAllRows<Row>((from, to) => page(part, from, to))));
  return results.flat();
}
