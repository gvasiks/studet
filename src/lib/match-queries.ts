import { cache } from "react";
import type { Country, Language } from "@/i18n/config";
import { supabase } from "@/lib/supabase";
import { localizedName } from "@/lib/names";
import { httpUrl } from "@/lib/application-channel";
import { getLevelCoefficients } from "@/lib/formula-queries";
import { getVuppYears } from "@/lib/vupp-stat-queries";
import { academicYearOf, type ExamLevel, type FormulaGate, type FormulaTerm } from "@/lib/formula";
import { FIXTURE_FORMULAS, FIXTURE_LEVEL_COEFFICIENTS, FIXTURE_REQUIREMENTS } from "@/lib/match-fixture";
import { asEntranceTest, type MatchFormula, type MatchRequirement } from "@/lib/match";
import { remember } from "@/lib/server-memo";
import { readAllRows, readAllRowsFor } from "@/lib/paging";

export type MatchData = {
  formulas: MatchFormula[];
  // Программы без формулы, но с подтверждёнными требованиями — уже без
  // programme_id из formulas (см. ниже), чтобы одна программа не попала
  // в обратный поиск дважды.
  requirements: MatchRequirement[];
  levelCoefficients: Record<ExamLevel, number>;
  // true — показаны выдуманные данные из match-fixture.ts (только `next dev`)
  isFixture: boolean;
};

// Выдуманные формулы — только локально: `next dev` с MATCH_FIXTURE=1.
// Условие по NODE_ENV намеренно жёсткое: в `next build` / `next start` его не
// обойти переменной окружения, иначе одна лишняя строка в настройках хостинга
// показала бы живым людям несуществующие программы с несуществующими
// коэффициентами.
function fixtureEnabled(): boolean {
  return process.env.NODE_ENV === "development" && process.env.MATCH_FIXTURE === "1";
}

// Только подтверждённые формулы: их отдаёт сама RLS-политика таблицы formula
// (анонимный ключ неподтверждённых не видит), .not("verified_at", ...) ниже
// — не защита, а пояснение того же условия. Программы, пропавшие с сайта
// вуза (missed_runs >= 2), скрыты политикой таблицы programme. Только
// вариант "ce": варианты для льготников и иностранцев — отдельная задача.
// Формулы и требования одинаковы для всех посетителей страны на одном языке
// — пять минут живут в памяти сервера, как данные каталога (server-memo.ts;
// замер 2026-10-17: 174 мс на каждый показ /match). Цена та же: после
// подтверждения в Studio формула появляется в /match с задержкой до пяти
// минут. Объект общий для всех запросов — только читать (страница лишь
// передаёт его в клиентскую форму).
export function getMatchData(language: Language, country: Country): Promise<MatchData> {
  return remember(`match:${country}:${language}`, 5 * 60 * 1000, () => loadMatchData(language, country));
}

const loadMatchData = cache(async (language: Language, country: Country): Promise<MatchData> => {
  if (fixtureEnabled()) {
    return {
      formulas: FIXTURE_FORMULAS,
      requirements: FIXTURE_REQUIREMENTS,
      levelCoefficients: FIXTURE_LEVEL_COEFFICIENTS,
      isFixture: true,
    };
  }

  const rows = await readAllRows((from, to) =>
    supabase
      .from("formula")
      .select(
        "id, programme_id, valid_from, source_url, source_doc, verified_at, programme!inner(slug, name_lv, name_en, degree_level, language_of_instruction, university!inner(slug, name_lv, name_en))",
      )
      .eq("variant", "ce")
      .eq("programme.university.country", country)
      .is("valid_to", null)
      .not("verified_at", "is", null)
      .order("valid_from", { ascending: false })
      .order("id")
      .range(from, to),
  );

  if (rows.length === 0) {
    const [requirements, levelCoefficients] = await Promise.all([
      getMatchRequirements(language, country, new Set()),
      getLevelCoefficients(),
    ]);
    return { formulas: [], requirements, levelCoefficients, isFixture: false };
  }

  // На программу — самая свежая формула (rows уже по убыванию valid_from)
  const latestByProgramme = new Map<string, (typeof rows)[number]>();
  for (const row of rows) if (!latestByProgramme.has(row.programme_id)) latestByProgramme.set(row.programme_id, row);
  const chosen = [...latestByProgramme.values()];
  const ids = chosen.map((row) => row.id);

  const programmeIdsWithFormula = new Set(chosen.map((row) => row.programme_id));
  const [terms, gates, levelCoefficients, requirements, pastYears] = await Promise.all([
    readAllRowsFor(ids, (part, from, to) =>
      supabase
        .from("formula_term")
        .select("formula_id, kind, subject, coefficient, optional, alternatives")
        .in("formula_id", part)
        .order("id")
        .range(from, to),
    ),
    readAllRowsFor(ids, (part, from, to) =>
      supabase
        .from("formula_gate")
        .select("formula_id, subject, min_percent")
        .in("formula_id", part)
        .order("id")
        .range(from, to),
    ),
    getLevelCoefficients(),
    getMatchRequirements(language, country, programmeIdsWithFormula),
    // прошлогодний конкурс есть только у Латвии (statistika.vupp.lv)
    country === "LV" ? getVuppYears([...programmeIdsWithFormula]) : Promise.resolve(new Map<string, number>()),
  ]);
  const termsByFormula = new Map<string, FormulaTerm[]>();
  for (const term of terms) {
    const list = termsByFormula.get(term.formula_id) ?? [];
    list.push({
      kind: term.kind as FormulaTerm["kind"],
      subject: term.subject,
      coefficient: Number(term.coefficient),
      optional: term.optional,
      alternatives: term.alternatives ?? [],
    });
    termsByFormula.set(term.formula_id, list);
  }
  const gatesByFormula = new Map<string, FormulaGate[]>();
  for (const gate of gates) {
    const list = gatesByFormula.get(gate.formula_id) ?? [];
    list.push({ subject: gate.subject, minPercent: Number(gate.min_percent) });
    gatesByFormula.set(gate.formula_id, list);
  }

  const formulas: MatchFormula[] = chosen.map((row) => {
    const programme = row.programme as unknown as {
      slug: string;
      name_lv: string | null;
      name_en: string | null;
      degree_level: string | null;
      language_of_instruction: string | null;
      university: { slug: string; name_lv: string; name_en: string | null };
    };
    return {
      formulaId: row.id,
      programmeSlug: programme.slug,
      programmeName: localizedName(programme, language),
      universitySlug: programme.university.slug,
      universityName: localizedName(programme.university, language),
      degreeLevel: programme.degree_level,
      language: programme.language_of_instruction,
      verifiedAt: row.verified_at as string,
      sourceUrl: httpUrl(row.source_url),
      rulesYear: academicYearOf(row.source_doc as string | null),
      terms: termsByFormula.get(row.id) ?? [],
      gates: gatesByFormula.get(row.id) ?? [],
      pastAdmissionYear: pastYears.get(row.programme_id),
    };
  });

  return { formulas, requirements, levelCoefficients, isFixture: false };
});

// excludeProgrammeIds — программы, у которых уже есть формула: их
// требования избыточны (формула строже — в ней те же предметы плюс веса),
// не показываем программу дважды. programme_requirement вложен в тот же
// запрос (PostgREST-эмбед по requirement_set_id), не отдельным запросом —
// раньше было два последовательных круга до Supabase на каждый визит
// /match, лишний вариант (ревью performance-tester, 2026-09-24).
async function getMatchRequirements(
  language: Language,
  country: Country,
  excludeProgrammeIds: Set<string>,
): Promise<MatchRequirement[]> {
  const readSets = (columns: string) =>
    readAllRows((from, to) =>
      supabase
        .from("programme_requirement_set")
        .select(
          columns +
            "programme!inner(slug, name_lv, name_en, university!inner(slug, name_lv, name_en)), " +
            "programme_requirement(subject, alternative_group)",
        )
        .eq("programme.university.country", country)
        .not("verified_at", "is", null)
        .order("id")
        .range(from, to),
    );
  // Запасной путь до миграции 20261205120000_entrance_tests.sql: пока колонки
  // entrance_test нет (42703) или на неё не выдано право (42501), /match
  // работает без строки об испытании. Убрать после применения миграции.
  let sets: unknown[];
  try {
    sets = await readSets("id, programme_id, source_url, verified_at, entrance_test, ");
  } catch (error) {
    const code = (error as { code?: string }).code;
    if (code !== "42703" && code !== "42501") throw error;
    sets = await readSets("id, programme_id, source_url, verified_at, ");
  }
  // Через unknown: два вложенных !inner плюс отдельный эмбед — supabase-js
  // не выводит форму строки из такой строки select (см. тот же приём в
  // listProgrammes, src/lib/catalog.ts).
  type RequirementSetRow = {
    id: string;
    programme_id: string;
    source_url: string | null;
    verified_at: string;
    programme: {
      slug: string;
      name_lv: string | null;
      name_en: string | null;
      university: { slug: string; name_lv: string; name_en: string | null };
    };
    programme_requirement: { subject: string; alternative_group: string | null }[];
    entrance_test?: string | null;
  };
  const rows = (sets as unknown as RequirementSetRow[]).filter(
    (row) => !excludeProgrammeIds.has(row.programme_id),
  );
  if (rows.length === 0) return [];

  return rows.map((row) => {
    const programme = row.programme;
    const items = row.programme_requirement;

    // Строки одного requirement_set группируются по alternative_group: строки
    // с одинаковым (непустым) значением — одна группа "нужен хотя бы один из
    // них"; alternative_group=null — своя группа из одного предмета.
    const groups = new Map<string, string[]>();
    for (const item of items) {
      const key = item.alternative_group ?? `__solo_${item.subject}`;
      const group = groups.get(key) ?? [];
      group.push(item.subject);
      groups.set(key, group);
    }

    return {
      requirementId: row.id,
      programmeSlug: programme.slug,
      programmeName: localizedName(programme, language),
      universitySlug: programme.university.slug,
      universityName: localizedName(programme.university, language),
      verifiedAt: row.verified_at as string,
      sourceUrl: httpUrl(row.source_url),
      subjectGroups: [...groups.values()],
      entranceTest: asEntranceTest(row.entrance_test),
    };
  });
}
