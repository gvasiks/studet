// Правило конкурса эстонской программы (ee_admission.rule) — чистая логика,
// без обращения к базе. Разбирает его pipeline/src/ee_rules.py: пока только
// у бакалавриата и цельного обучения Тартуского университета и TalTech
// (docs/PLAN-ESTONIA.md, раздел 9).
//
// Две модели:
// - weighted (Тартуский университет): балл — сумма результатов по шкале
//   0–100, умноженных на доли; вариантов формулы бывает несколько,
//   засчитывается лучший. Пороги «для подачи» и «гарантирует место»,
//   надбавки за широкую математику и медаль — со страниц ut.ee.
// - thresholds (TalTech): балла нет, есть минимумы по госэкзаменам «для
//   подачи» и «гарантирует место» и число мест.
//
// Правило — факт без подтверждения человеком (решение владельца 2026-10-11).
// Форма проверяется строго: что-то незнакомое — правило не показывается
// вовсе, а не показывается наполовину.

export type EeExam = "estonian" | "math";

/** Составляющая балла: госэкзамен или другое (испытание вуза, письмо) — название по-эстонски. */
export type EeRulePart = ({ exam: EeExam } | { other: string }) & { weight: number };

export type EeEnglishLevel = "B2" | "C1";

export type EeWeightedRule = {
  model: "weighted";
  variants: EeRulePart[][];
  applyMin: number | null;
  guaranteeMin: number | null;
  wideMathBonus: number | null;
  medalBonus: number | null;
  english: EeEnglishLevel | null;
};

export type EeThresholdSet = {
  math: number;
  estonian: number;
  estonianSecond: number;
  english: EeEnglishLevel | null;
};

export type EeThresholdRule = {
  model: "thresholds";
  apply: EeThresholdSet | null;
  guarantee: EeThresholdSet;
  places: number | null;
  /** false — места получают все, кто выше порога, рейтинга нет. */
  ranking: boolean;
};

export type EeRule = EeWeightedRule | EeThresholdRule;

type Raw = Record<string, unknown>;

const isObject = (value: unknown): value is Raw => typeof value === "object" && value !== null && !Array.isArray(value);
const isPoints = (value: unknown): value is number =>
  typeof value === "number" && Number.isInteger(value) && value >= 0 && value <= 100;
const pointsOrNull = (value: unknown): number | null | undefined =>
  value === null || value === undefined ? null : isPoints(value) ? value : undefined;
const englishOf = (value: unknown): EeEnglishLevel | null | undefined =>
  value === undefined || value === null ? null : value === "B2" || value === "C1" ? value : undefined;

function partOf(value: unknown): EeRulePart | null {
  if (!isObject(value) || !isPoints(value.weight) || value.weight === 0) return null;
  if (value.exam === "estonian" || value.exam === "math") return { exam: value.exam, weight: value.weight };
  if (typeof value.other === "string" && value.other.trim() !== "") return { other: value.other, weight: value.weight };
  return null;
}

function weightedOf(value: Raw): EeWeightedRule | null {
  if (!Array.isArray(value.variants) || value.variants.length === 0) return null;
  const variants: EeRulePart[][] = [];
  for (const rawVariant of value.variants) {
    if (!Array.isArray(rawVariant) || rawVariant.length === 0) return null;
    const parts = rawVariant.map(partOf);
    if (parts.some((part) => part === null)) return null;
    const variant = parts as EeRulePart[];
    if (variant.reduce((sum, part) => sum + part.weight, 0) !== 100) return null;
    variants.push(variant);
  }
  const applyMin = pointsOrNull(value.apply_min);
  const guaranteeMin = pointsOrNull(value.guarantee_min);
  const wideMathBonus = pointsOrNull(value.wide_math_bonus);
  const medalBonus = pointsOrNull(value.medal_bonus);
  const requirements = value.requirements ?? {};
  if (!isObject(requirements)) return null;
  const english = englishOf(requirements.english);
  if ([applyMin, guaranteeMin, wideMathBonus, medalBonus, english].includes(undefined)) return null;
  return {
    model: "weighted",
    variants,
    applyMin: applyMin as number | null,
    guaranteeMin: guaranteeMin as number | null,
    wideMathBonus: wideMathBonus as number | null,
    medalBonus: medalBonus as number | null,
    english: english as EeEnglishLevel | null,
  };
}

function thresholdSetOf(value: unknown): EeThresholdSet | null {
  if (!isObject(value)) return null;
  const english = englishOf(value.english);
  if (!isPoints(value.math) || !isPoints(value.estonian) || !isPoints(value.estonian_second) || english === undefined) {
    return null;
  }
  return { math: value.math, estonian: value.estonian, estonianSecond: value.estonian_second, english };
}

function thresholdsOf(value: Raw): EeThresholdRule | null {
  const guarantee = thresholdSetOf(value.guarantee);
  if (guarantee === null || typeof value.ranking !== "boolean") return null;
  const apply = value.apply === null || value.apply === undefined ? null : thresholdSetOf(value.apply);
  if (apply === null && value.apply !== null && value.apply !== undefined) return null;
  const places = value.places === null || value.places === undefined ? null : value.places;
  if (places !== null && !(typeof places === "number" && Number.isInteger(places) && places > 0)) return null;
  // с рейтингом нужны порог для подачи и число мест; без рейтинга их нет
  if (value.ranking ? apply === null || places === null : apply !== null || places !== null) return null;
  return { model: "thresholds", apply, guarantee, places: places as number | null, ranking: value.ranking };
}

export function parseRule(value: unknown): EeRule | null {
  if (!isObject(value)) return null;
  if (value.model === "weighted") return weightedOf(value);
  if (value.model === "thresholds") return thresholdsOf(value);
  return null;
}

// Условия магистратуры из решения вуза (ee_next_rule, модель text, пишет
// pipeline/src/ee_load_taltech_conditions.py): требования к образованию,
// испытания и порог по шкале 0–10 — текстом по-эстонски, как в решении.
// Сайт их не переводит и не разбирает: только подписывает.
export type EeStudyFormCode = "P" | "S" | "P/S";

export type EeTextRule = {
  model: "text";
  /** P — дневное обучение, S — сессиями, P/S — оба. */
  studyForm: EeStudyFormCode;
  education: string;
  tests: string;
  threshold: string;
  /** Условия для иностранцев, если у них свои. */
  foreignTests: string | null;
  foreignThreshold: string | null;
  /** Иностранцу нужен GRE (сноска решения). */
  gre: boolean;
};

const text = (value: unknown): string | null => (typeof value === "string" && value.trim() !== "" ? value : null);
const textOrNull = (value: unknown): string | null | undefined =>
  value === null || value === undefined ? null : text(value) ?? undefined;

export function parseTextRule(value: unknown): EeTextRule | null {
  if (!isObject(value) || value.model !== "text") return null;
  const studyForm = value.study_form;
  if (studyForm !== "P" && studyForm !== "S" && studyForm !== "P/S") return null;
  const education = text(value.education);
  const tests = text(value.tests);
  const threshold = text(value.threshold);
  const foreignTests = textOrNull(value.foreign_tests);
  const foreignThreshold = textOrNull(value.foreign_threshold);
  if (!education || !tests || !threshold || foreignTests === undefined || foreignThreshold === undefined) return null;
  if (typeof value.gre !== "boolean") return null;
  return { model: "text", studyForm, education, tests, threshold, foreignTests, foreignThreshold, gre: value.gre };
}

// Условия бакалавриата, интегрированного и прикладного высшего, у которых
// пороги не разбираются (тест, собеседование, средняя оценка, две формы
// обучения): столбец «нужный результат» решения вуза по строкам, по-эстонски
// (ee_next_rule, модель results). Сайт их не переводит и не разбирает.
export type EeResultsRule = {
  model: "results";
  lines: string[];
  /** Решение требует от иностранцев SAT (сноска с исключениями). */
  sat: boolean;
};

export function parseResultsRule(value: unknown): EeResultsRule | null {
  if (!isObject(value) || value.model !== "results") return null;
  const lines = value.lines;
  if (!Array.isArray(lines) || lines.length === 0) return null;
  const parsed = lines.map(text);
  if (parsed.some((line) => line === null)) return null;
  if (typeof value.sat !== "boolean") return null;
  return { model: "results", lines: parsed as string[], sat: value.sat };
}
