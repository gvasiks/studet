import { describe, expect, it } from "vitest";
import { calculateScore, extraKey, type ExamResult, type FormulaTerm } from "./formula";

// Ревью 2026-09, пункт 02: "ежегодная сверка коэффициентов идёт без
// страховки — поехавшую цифру заметят пользователи, а не тест". У РТУ
// и Вентспилса, в отличие от ЛУ, не нашлось опубликованного вузом
// числового примера (только формулы-коэффициенты, без разбора
// "вход → результат") — проверено вручную на обеих страницах перед
// тем, как писать эти тесты, а не принято на слово из отчёта.
//
// Вместо этого — прямая регрессия на сами коэффициенты, которые
// pipeline/src/seed_formulas.py кладёт в базу: по одному кейсу на
// КАЖДЫЙ различающийся набор коэффициентов среди всех 35 засеянных
// формул (программы с одинаковым набором — как datorzinatnes-bakalaurs
// и biznesa-vadiba-bakalaurs у Вентспилса — по построению посчитают
// одинаково, поэтому достаточно проверить один раз на группу).
// "Ekonomika" ЛУ сюда не входит — она уже покрыта formula.test.ts как
// единственный настоящий опубликованный вузом пример.
//
// Вход везде один и тот же: 100% на каждый CE-предмет формулы на
// augstākā līmenī (коэффициент уровня 1,0) и 100 на каждое именованное
// entrance_exam/certificate слагаемое. При таком вводе среднее по всем
// CE тоже равно 100, и итог — просто (сумма коэффициентов формулы) × 100:
// сверить ожидаемое число можно глазами по самим коэффициентам, без
// калькулятора. Так и держим протокол этого файла: если через год
// seed_formulas.py поправят, а этот файл — забудут, тест покраснеет.
const LEVEL_COEFFICIENTS = { augstakais: 1.0, optimalais: 0.75, vispaarigais: 0.5 };

function scoreAllTermsAt100(terms: FormulaTerm[]) {
  const ceSubjects = terms.filter((t) => t.kind === "ce" && t.subject).map((t) => t.subject as string);
  const examResults: ExamResult[] = ceSubjects.map((subject) => ({ subject, percent: 100, level: "augstakais" }));

  const extraTerms = terms.filter((t) => t.kind === "certificate" || t.kind === "entrance_exam");
  const extras = Object.fromEntries(extraTerms.map((term) => [extraKey(term), 100]));

  return calculateScore(terms, [], examResults, LEVEL_COEFFICIENTS, extras).total;
}

type Case = { label: string; terms: FormulaTerm[]; expectedTotal: number };

const cases: Case[] = [
  {
    // Ventspils: programmesanas-specialists, datorzinatnes-bakalaurs, biznesa-vadiba-bakalaurs
    label: "Ventspils — math0.6/en0.2/lv0.1/avg0.1 (3 программы)",
    terms: [
      { kind: "ce", subject: "mathematics", coefficient: 0.6 },
      { kind: "ce", subject: "english", coefficient: 0.2 },
      { kind: "ce", subject: "latvian", coefficient: 0.1 },
      { kind: "ce_average", subject: null, coefficient: 0.1 },
    ],
    expectedTotal: 100, // (0.6+0.2+0.1+0.1) × 100
  },
  {
    label: "Ventspils — jaunuznemumu-vadiba (entrance_exam безымянный)",
    terms: [
      { kind: "ce", subject: "mathematics", coefficient: 0.15 },
      { kind: "ce", subject: "english", coefficient: 0.15 },
      { kind: "entrance_exam", subject: null, coefficient: 0.6 },
      { kind: "ce_average", subject: null, coefficient: 0.1 },
    ],
    expectedTotal: 100,
  },
  {
    // Ventspils: vadibzinatne-lv-distance, vadibzinatne-en-full_time
    label: "Ventspils — math0.4/en0.4/lv0.1/avg0.1 (2 программы)",
    terms: [
      { kind: "ce", subject: "mathematics", coefficient: 0.4 },
      { kind: "ce", subject: "english", coefficient: 0.4 },
      { kind: "ce", subject: "latvian", coefficient: 0.1 },
      { kind: "ce_average", subject: null, coefficient: 0.1 },
    ],
    expectedTotal: 100,
  },
  {
    // Ventspils 2027/28: vadibzinatne-en-full_time (VENTA_2027_SEEDS) — собеседование вместо латышского
    label: "Ventspils 2027/28 — math0.2/en0.3/interview0.4/avg0.1",
    terms: [
      { kind: "ce", subject: "mathematics", coefficient: 0.2 },
      { kind: "ce", subject: "english", coefficient: 0.3 },
      { kind: "entrance_exam", subject: "interview", coefficient: 0.4 },
      { kind: "ce_average", subject: null, coefficient: 0.1 },
    ],
    expectedTotal: 100,
  },
  {
    // Ventspils: elektronika-bakalaurs. Физика — необязательное слагаемое
    // (optional в базе): при 100% по физике итог 110, без неё был бы 100.
    label: "Ventspils — elektronika-bakalaurs (CE физика сверху)",
    terms: [
      { kind: "ce", subject: "mathematics", coefficient: 0.6 },
      { kind: "ce", subject: "english", coefficient: 0.2 },
      { kind: "ce", subject: "latvian", coefficient: 0.1 },
      { kind: "ce", subject: "physics", coefficient: 0.1, optional: true },
      { kind: "ce_average", subject: null, coefficient: 0.1 },
    ],
    expectedTotal: 110,
  },
  {
    label: "Ventspils — valodas-sazina-un-kulturvide",
    terms: [
      { kind: "ce", subject: "english", coefficient: 0.4 },
      { kind: "ce", subject: "latvian", coefficient: 0.4 },
      { kind: "ce", subject: "mathematics", coefficient: 0.1 },
      { kind: "ce_average", subject: null, coefficient: 0.1 },
    ],
    expectedTotal: 100,
  },
  {
    // LU: business-administration-lv, e-business-management, financial-management,
    // accounting-analysis-and-audit, occupational-health-and-safety-at-work
    // (economics — тот же набор, но покрыт отдельно в formula.test.ts)
    label: "LU — lv1.5/en1/math6.5/avg1 (5 программ + economics)",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 1.5 },
      { kind: "ce", subject: "english", coefficient: 1.0 },
      { kind: "ce", subject: "mathematics", coefficient: 6.5 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    // LU: business-administration-en, international-economics-and-commercial-diplomacy-en
    label: "LU — lv1/en3.5/math4.5/avg1 (2 программы)",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 1.0 },
      { kind: "ce", subject: "english", coefficient: 3.5 },
      { kind: "ce", subject: "mathematics", coefficient: 4.5 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    // LU: information-management, communication-science, cultural-and-social-anthropology,
    // political-science, social-work-in-riga-and-ul-branches, sociology
    label: "LU — lv3.5/en3.5/math2/avg1/socialstudies1 (6 программ)",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 3.5 },
      { kind: "ce", subject: "english", coefficient: 3.5 },
      { kind: "ce", subject: "mathematics", coefficient: 2.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
      { kind: "ce", subject: "socialstudies", coefficient: 1.0 },
    ],
    expectedTotal: 1100,
  },
  {
    label: "LU — cultural-and-social-anthropology-en",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 1.0 },
      { kind: "ce", subject: "english", coefficient: 6.0 },
      { kind: "ce", subject: "mathematics", coefficient: 2.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
      { kind: "ce", subject: "socialstudies", coefficient: 1.0 },
    ],
    expectedTotal: 1100,
  },
  {
    label: "LU — international-economics-and-commercial-diplomacy-lv",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 2.5 },
      { kind: "ce", subject: "english", coefficient: 2.5 },
      { kind: "ce", subject: "mathematics", coefficient: 4.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    label: "LU — english-european-languages-and-business-studies",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 2.0 },
      { kind: "ce", subject: "english", coefficient: 4.5 },
      { kind: "ce", subject: "mathematics", coefficient: 2.5 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    label: "LU — philosophy",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 3.0 },
      { kind: "ce", subject: "english", coefficient: 5.0 },
      { kind: "ce", subject: "mathematics", coefficient: 1.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    label: "LU — latvian-studies",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 6.0 },
      { kind: "ce", subject: "english", coefficient: 2.0 },
      { kind: "ce", subject: "mathematics", coefficient: 1.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    label: "LU — history-and-archeology",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 3.5 },
      { kind: "ce", subject: "english", coefficient: 3.5 },
      { kind: "ce", subject: "mathematics", coefficient: 2.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
      { kind: "ce", subject: "history", coefficient: 1.0 },
    ],
    expectedTotal: 1100,
  },
  {
    label: "LU — asian-and-intercultural-studies",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 2.0 },
      { kind: "ce", subject: "english", coefficient: 6.0 },
      { kind: "ce", subject: "mathematics", coefficient: 1.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    label: "LU — art-1 (entrance_exam с меткой art_test)",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 2.5 },
      { kind: "ce", subject: "english", coefficient: 1.5 },
      { kind: "ce", subject: "mathematics", coefficient: 1.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
      { kind: "entrance_exam", subject: "art_test", coefficient: 0.4 },
    ],
    expectedTotal: 640,
  },
  {
    label: "LU — psychology-1",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 2.5 },
      { kind: "ce", subject: "english", coefficient: 4.0 },
      { kind: "ce", subject: "mathematics", coefficient: 2.5 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    label: "LU — primary-education-teacher (entrance_exam с меткой interview)",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 2.0 },
      { kind: "ce", subject: "english", coefficient: 1.0 },
      { kind: "ce", subject: "mathematics", coefficient: 1.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
      { kind: "entrance_exam", subject: "interview", coefficient: 5.0 },
    ],
    expectedTotal: 1000,
  },
  {
    label: "LU — sports-technology-and-public-health",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 4.0 },
      { kind: "ce", subject: "english", coefficient: 4.0 },
      { kind: "ce", subject: "mathematics", coefficient: 1.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    label: "LU — biology (выделенный предмет biology помимо lv/en/math)",
    terms: [
      { kind: "ce", subject: "latvian", coefficient: 1.5 },
      { kind: "ce", subject: "english", coefficient: 1.0 },
      { kind: "ce", subject: "mathematics", coefficient: 2.5 },
      { kind: "ce", subject: "biology", coefficient: 4.0 },
      { kind: "ce_average", subject: null, coefficient: 1.0 },
    ],
    expectedTotal: 1000,
  },
  {
    // RTU Rīgas Biznesa skola: ibx-02c60, dbt-02c60 — три именованных
    // entrance_exam в одной формуле (english_test/interview/math_test)
    label: "RTU RBS — три именованных entrance_exam (2 программы)",
    terms: [
      { kind: "ce", subject: "mathematics", coefficient: 0.25 },
      { kind: "ce", subject: "latvian", coefficient: 0.25 },
      { kind: "ce", subject: "english", coefficient: 1.0 },
      { kind: "entrance_exam", subject: "english_test", coefficient: 0.25 },
      { kind: "entrance_exam", subject: "interview", coefficient: 0.25 },
      { kind: "entrance_exam", subject: "math_test", coefficient: 0.25 },
      { kind: "ce_average", subject: null, coefficient: 0.5 },
    ],
    expectedTotal: 275,
  },
];

describe("calculateScore — регрессия по всем засеянным формулам (pipeline/src/seed_formulas.py)", () => {
  it.each(cases)("$label → $expectedTotal", ({ terms, expectedTotal }) => {
    expect(scoreAllTermsAt100(terms)).toBeCloseTo(expectedTotal, 2);
  });
});

// RSU (pipeline/src/formulas_rsu.py): проценты приложений документа как
// коэффициенты, итог — 100 баллов (п. 25 правил). Все различающиеся наборы
// CE-слагаемых; при 100% по каждому предмету итог обязан быть ровно 100.
// Формулы с OSPPP (шкала 0–10) сюда не входят: у них вход не 100.
const rsuSets: Array<[string, Array<[string, number]>]> = [
  ["10/45/45 (массаж, врач-помощник, соц. работа, мультимедиа, межд. отношения)", [["mathematics", 0.1], ["latvian", 0.45], ["english", 0.45]]],
  ["20/40/40 (психология)", [["mathematics", 0.2], ["latvian", 0.4], ["english", 0.4]]],
  ["10/50/40 (PR)", [["mathematics", 0.1], ["latvian", 0.5], ["english", 0.4]]],
  ["40/30/30 (бизнес и устойчивая экономика)", [["mathematics", 0.4], ["latvian", 0.3], ["english", 0.3]]],
  ["30/30/40 (бизнес и стартапы, англ.)", [["mathematics", 0.3], ["latvian", 0.3], ["english", 0.4]]],
  ["15/45/40 (маркетинг)", [["mathematics", 0.15], ["latvian", 0.45], ["english", 0.4]]],
  ["30/40/30 (право)", [["mathematics", 0.3], ["latvian", 0.4], ["english", 0.3]]],
  ["10/55/35 (журналистика)", [["mathematics", 0.1], ["latvian", 0.55], ["english", 0.35]]],
  ["био 40 (физиотерапия)", [["biology", 0.4], ["mathematics", 0.2], ["latvian", 0.2], ["english", 0.2]]],
  ["био 40 / химия 40 (зубоврачевание)", [["biology", 0.4], ["chemistry", 0.4], ["mathematics", 0.05], ["latvian", 0.1], ["english", 0.05]]],
];

describe("calculateScore — RSU: сумма процентов приложений даёт 100", () => {
  it.each(rsuSets)("%s", (_label, pairs) => {
    const terms: FormulaTerm[] = pairs.map(([subject, coefficient]) => ({ kind: "ce", subject, coefficient }));
    expect(scoreAllTermsAt100(terms)).toBeCloseTo(100, 2);
  });
});

// ЛУ 2027/28 (pipeline/src/formulas_lu.py --year 2027; LU_2027_CHANGED в
// confirm_new_edition.py): шесть формул, изменившихся против 2026/27. Вход —
// максимум каждого слагаемого по документу: CE 100 %, оценка аттестата 10,
// испытание — по его шкале (100 или 1000). Итог по шкале ЛУ — 1000 (п. 1.10);
// у Sociālais darbs необязательное CE sociālajās zinātnēs даёт сверху +100.
type LuCase = [string, FormulaTerm[], number, number];
const ce = (subject: string, coefficient: number, optional = false): FormulaTerm => ({ kind: "ce", subject, coefficient, optional });
const luChanged2027: LuCase[] = [
  ["Psiholoģija — испытание 7 × 100", [ce("latvian", 1), ce("english", 1), ce("mathematics", 0.5), { kind: "ce_average", subject: null, coefficient: 0.5 }, { kind: "entrance_exam", subject: null, coefficient: 7 }], 100, 1000],
  ["Pirmsskolas skolotājs — испытание 5 × 100", [ce("latvian", 2), ce("english", 1), ce("mathematics", 1), { kind: "ce_average", subject: null, coefficient: 1 }, { kind: "entrance_exam", subject: null, coefficient: 5 }], 100, 1000],
  ["Arodveselība — испытание 0,8 × 1000", [ce("latvian", 0.8), ce("english", 0.2), ce("mathematics", 0.8), { kind: "ce_average", subject: null, coefficient: 0.2 }, { kind: "entrance_exam", subject: null, coefficient: 0.8, optional: true }], 1000, 1000],
  ["Ģeoinformātika — испытание 0,5 × 1000", [ce("latvian", 0.5), ce("english", 0.5), ce("mathematics", 1), ce("geography", 1.5, true), { kind: "ce_average", subject: null, coefficient: 0.5 }, { kind: "certificate", subject: "geography", coefficient: 10 }, { kind: "entrance_exam", subject: null, coefficient: 0.5, optional: true }], 1000, 1000],
  ["Ģeogrāfija — CE ģeogrāfijā 3 × 100", [ce("latvian", 1.5), ce("english", 1.5), ce("mathematics", 1), ce("geography", 3, true), { kind: "ce_average", subject: null, coefficient: 1 }, { kind: "certificate", subject: "geography", coefficient: 20 }], 0, 1000],
  ["Sociālais darbs — с необязательным CE sociālajās zinātnēs", [ce("latvian", 3.5), ce("english", 3.5), ce("mathematics", 2), ce("socialstudies", 1, true), { kind: "ce_average", subject: null, coefficient: 1 }], 0, 1100],
];

describe("calculateScore — ЛУ 2027/28: изменившиеся формулы при максимальном вводе", () => {
  it.each(luChanged2027)("%s", (_label, terms, examMax, expected) => {
    const examResults: ExamResult[] = terms
      .filter((t) => t.kind === "ce" && t.subject)
      .map((t) => ({ subject: t.subject as string, percent: 100, level: "augstakais" }));
    const extras = Object.fromEntries(
      terms
        .filter((t) => t.kind === "certificate" || t.kind === "entrance_exam")
        .map((t) => [extraKey(t), t.kind === "certificate" ? 10 : examMax]),
    );
    expect(calculateScore(terms, [], examResults, LEVEL_COEFFICIENTS, extras).total).toBeCloseTo(expected, 2);
  });
});

// ЛУ 2027/28, «CE fizikā vai CE ķīmijā, vai CE bioloģijā» (Ārstniecība, решение
// владельца 2026-12-08 «Подтверждаю науки ЛУ»): физика с заменами химией и
// биологией, засчитывается лучший результат с учётом уровня.
describe("calculateScore — ЛУ 2027/28: физика, химия или биология", () => {
  const medicine: FormulaTerm[] = [
    ce("latvian", 1), ce("english", 1), ce("mathematics", 1),
    { kind: "ce", subject: "physics", coefficient: 6, alternatives: ["biology", "chemistry"] },
    { kind: "ce_average", subject: null, coefficient: 1 },
  ];
  const base: ExamResult[] = ["latvian", "english", "mathematics"].map((subject) => ({ subject, percent: 100, level: "augstakais" }));

  it("максимум — 1000", () => {
    const exams = [...base, { subject: "biology", percent: 100, level: "augstakais" } as ExamResult];
    expect(calculateScore(medicine, [], exams, LEVEL_COEFFICIENTS, {}).total).toBeCloseTo(1000, 2);
  });

  it("сдано несколько — берётся лучший с учётом уровня", () => {
    const exams: ExamResult[] = [
      ...base,
      { subject: "chemistry", percent: 90, level: "optimalais" }, // 67,5
      { subject: "biology", percent: 80, level: "augstakais" }, // 80
    ];
    // 100 + 100 + 100 + 6 × 80 (биология 80 > химия 90 × 0,75) + среднее CE у ЛУ по сырым процентам (100+100+100+90+80)/5 = 94
    expect(calculateScore(medicine, [], exams, LEVEL_COEFFICIENTS, {}).total).toBeCloseTo(300 + 480 + 94, 2);
  });
});

// RTU 2027/28 (Senāta 23.11.2026. Nr. 707; решение владельца 2026-12-12
// «Подтверждаю RTU»). Ввод: 100 % на высшем уровне, оценки 10.
const grade = (coefficient: number): FormulaTerm => ({ kind: "entrance_exam", subject: "grade10", coefficient });
const certificateAverage: FormulaTerm = { kind: "certificate", subject: "average", coefficient: 7.5 };
const average = (coefficient: number): FormulaTerm => ({ kind: "ce_average", subject: null, coefficient });
const core = (math: number, latvian: number, language: number): FormulaTerm[] => [
  ce("mathematics", math),
  ce("latvian", latvian),
  { ...ce("english", language), alternatives: ["french", "german", "russian"] },
];
const rtu2027: [string, FormulaTerm[], number][] = [
  ["Tiesību zinātne, Dizaina tehnoloģijas, Pārtikas produktu pārstrāde", [...core(1, 1, 1), average(0.5)], 350],
  ["Eiropas valodu un kultūras studijas", [...core(1, 2, 2), average(0.05)], 505],
  ["Logopēdija", [...core(0.75, 0.75, 0.75), ce("biology", 0.75, true), grade(7.5), average(0.05)], 380],
  ["педагогические программы", [...core(0.75, 0.75, 0.75), certificateAverage, grade(15), average(0.05)], 455],
  ["Sociālais darbinieks", [...core(0.75, 0.75, 0.75), grade(5.5), average(0.5)], 330],
];

describe("calculateScore — RTU 2027/28 при максимальном вводе", () => {
  it.each(rtu2027)("%s", (_label, terms, expected) => {
    const exams: ExamResult[] = terms
      .filter((t) => t.kind === "ce" && t.subject)
      .map((t) => ({ subject: t.subject as string, percent: 100, level: "augstakais" }));
    const extras = { "entrance_exam:grade10": 10, "certificate:average": 10 };
    expect(calculateScore(terms, [], exams, LEVEL_COEFFICIENTS, extras).total).toBeCloseTo(expected, 2);
  });
});
