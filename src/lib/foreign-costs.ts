// Стоимость года для иностранных абитуриентов — чистая логика, без базы
// (docs/PLAN-FOREIGNERS.md, шаг 1; миграция 20261108120000_foreign_costs.sql).
// Сюда приходят только подтверждённые человеком строки: неподтверждённые
// отсекает политика доступа в базе (правило 6).

// Пошлины за регистрацию ВНЖ (75 €) здесь нет намеренно: с 15.09.2026 новый
// закон об иммиграции (ст. 24, ч. 2) требует регистрировать только постоянное
// разрешение, а временное — нет. Строка в базе осталась, но не показывается.
export const COUNTRY_COST_CODES = [
  "residence_permit_review",
  "long_stay_visa",
  "means_per_month",
] as const;
export type CountryCostCode = (typeof COUNTRY_COST_CODES)[number];

export const FEE_KINDS = ["tuition", "application_fee", "enrolment_fee"] as const;
export type FeeKind = (typeof FEE_KINDS)[number];

/** eu — граждане ЕС, ЕЭЗ и Швейцарии; non_eu — все остальные. */
export type AppliesTo = "eu" | "non_eu";

export type CountryCost = {
  code: CountryCostCode;
  appliesTo: AppliesTo;
  amount: number;
  currency: string;
  period: "once" | "month";
  validFrom: string;
  validTo: string | null;
  sourceTitle: string;
  sourceUrl: string;
  verifiedAt: string;
};

export type ProgrammeFee = {
  kind: FeeKind;
  appliesTo: AppliesTo;
  amount: number;
  currency: string;
  period: "year" | "once";
  academicYear: string;
  sourceUrl: string;
  verifiedAt: string;
  /** Кому ещё вуз даёт цену eu (миграция 20261108130000); null — только ЕС, ЕЭЗ, Швейцария. */
  euScope: EuScope | null;
};

export const EU_SCOPES = ["eu_efta_candidates", "eu_long_term_residents"] as const;
/** eu_efta_candidates — и гражданам ЕАСТ и стран-кандидатов в ЕС (РТУ);
 * eu_long_term_residents — и держателям долгосрочного ВНЖ ЕС и членам семей (ЛУ). */
export type EuScope = (typeof EU_SCOPES)[number];

/** Чья ещё цена eu — для пометки под ценами; null — пометка не нужна. */
export function euPriceScope(fees: ProgrammeFee[]): EuScope | null {
  return fees.find((fee) => fee.euScope !== null)?.euScope ?? null;
}

/** Место в общежитиях вуза за месяц: от самой дешёвой комнаты до самой дорогой. */
export type HousingCost = {
  amountMin: number;
  amountMax: number;
  currency: string;
  validFrom: string;
  sourceTitle: string;
  sourceUrl: string;
  verifiedAt: string;
};

/** Цены общежития, действующие на дату: строка с самой поздней датой начала. */
export function currentHousingCost(rows: HousingCost[], today: Date): HousingCost | null {
  const day = isoDay(today);
  let best: HousingCost | null = null;
  for (const row of rows) {
    if (row.validFrom > day) continue;
    if (!best || row.validFrom > best.validFrom) best = row;
  }
  return best;
}

// Даты сравниваются строками «ГГГГ-ММ-ДД»: так не нужно думать о часовых поясах.
function isoDay(date: Date): string {
  return date.toISOString().slice(0, 10);
}

/** Суммы, действующие на дату: по одной на код и группу — с самой поздней датой начала. */
export function currentCountryCosts(costs: CountryCost[], today: Date): CountryCost[] {
  const day = isoDay(today);
  const best = new Map<string, CountryCost>();
  for (const cost of costs) {
    if (cost.validFrom > day) continue;
    if (cost.validTo !== null && cost.validTo <= day) continue;
    const key = `${cost.code}:${cost.appliesTo}`;
    const prior = best.get(key);
    if (!prior || cost.validFrom > prior.validFrom) best.set(key, cost);
  }
  return [...best.values()];
}

/** Платы программы для группы: по одной на вид — за самый поздний учебный год. */
export function feesFor(fees: ProgrammeFee[], appliesTo: AppliesTo): Partial<Record<FeeKind, ProgrammeFee>> {
  const result: Partial<Record<FeeKind, ProgrammeFee>> = {};
  for (const fee of fees) {
    if (fee.appliesTo !== appliesTo) continue;
    const prior = result[fee.kind];
    if (!prior || fee.academicYear > prior.academicYear) result[fee.kind] = fee;
  }
  return result;
}

export function costFor(costs: CountryCost[], code: CountryCostCode, appliesTo: AppliesTo): CountryCost | null {
  return costs.find((cost) => cost.code === code && cost.appliesTo === appliesTo) ?? null;
}

/**
 * Обязательные платежи первого года для группы: плата за год, разовые взносы
 * вуза, пошлины за ВНЖ (рассмотрение и регистрация). Виза в сумму не входит —
 * она нужна не всем; подтверждение средств — не расход, а сумма, которую
 * нужно показать. null — без платы за обучение итог не считается вовсе:
 * сумма одних пошлин выглядела бы ценой года. null и тогда, когда взнос вуза
 * известен только за другой учебный год, чем плата: такая сумма не была бы
 * ценой ни одного из двух лет (ревью 2026-11-29). Сами строки показываются.
 */
export function firstYearTotal(
  fees: Partial<Record<FeeKind, ProgrammeFee>>,
  costs: CountryCost[],
  appliesTo: AppliesTo,
): { amount: number; currency: string } | null {
  const tuition = fees.tuition;
  if (!tuition || tuition.period !== "year") return null;
  const parts: { amount: number; currency: string }[] = [tuition];
  for (const fee of [fees.application_fee, fees.enrolment_fee]) {
    if (!fee) continue;
    if (fee.academicYear !== tuition.academicYear) return null;
    parts.push(fee);
  }
  const permit = costFor(costs, "residence_permit_review", appliesTo);
  if (permit) parts.push(permit);
  // Разные валюты не складываем: итог был бы бессмыслицей.
  if (parts.some((part) => part.currency !== tuition.currency)) return null;
  return { amount: parts.reduce((sum, part) => sum + part.amount, 0), currency: tuition.currency };
}

/** «1 234 €» / «€1,234» — по языку; копейки — только если они есть. */
export function formatMoney(amount: number, currency: string, language: string): string {
  const whole = Number.isInteger(amount);
  return new Intl.NumberFormat(language, {
    style: "currency",
    currency,
    minimumFractionDigits: whole ? 0 : 2,
    maximumFractionDigits: whole ? 0 : 2,
  }).format(amount);
}
