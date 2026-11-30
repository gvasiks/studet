import { CARD_MEMORY_MS, remember } from "@/lib/server-memo";
import { cache } from "react";
import { supabase } from "@/lib/supabase";
import type { OutcomeRow } from "@/lib/outcomes";

export type ProgrammeOutcome = {
  fieldCode: string;
  // План 2026-09-21, пункт 01: направление подтверждается не по одной
  // строке, а по правилу целиком (docs/checks/PROGRAMME-FIELD-REVIEW.md) —
  // страница программы показывает разную оговорку в зависимости от того,
  // как именно подтверждена ЭТА конкретная строка.
  verificationMethod: "manual" | "rule" | null;
  rows: OutcomeRow[];
};

// Гейт — на подтверждённом направлении, а не на самих данных о
// выпускниках: сами цифры — официальная открытая статистика (ИЗМ/ЦСУ),
// а вот привязка "эта программа = эта группа программ" — наша
// черновая разметка по названию (pipeline/src/seed_programme_fields.py).
// Неверно подобранная группа подставила бы программе чужие зарплаты, и
// человек, выбирающий будущее, увидел бы их как факт — поэтому пока
// programme_field.verified_at пуст, блок не показывается вовсе.
// Проверка здесь, в приложении, а не в RLS: сам код направления
// безобиден и открыт для фильтра в анкете (пункт 16), вредно только
// показывать под ним доходы.
const loadProgrammeOutcome = cache(
  async (programmeId: string, universityId: string): Promise<ProgrammeOutcome | null> => {
    // Направление программы и все строки статистики её вуза — одновременно,
    // одним кругом к базе; нужная группа выбирается ниже. Строк у вуза —
    // десятки, у крупнейших — несколько сотен (замер 2026-10-17: два
    // последовательных запроса стоили карточке ~70 мс).
    const [{ data: field, error }, { data: all, error: outcomeError }] = await Promise.all([
      supabase
        .from("programme_field")
        .select("field_code, verification_method")
        .eq("programme_id", programmeId)
        .not("verified_at", "is", null)
        .maybeSingle(),
      supabase
        .from("graduate_outcome")
        .select("programme_group, graduation_year, tax_year, level_code, graduates, employed, median_income_eur")
        .eq("university_id", universityId),
    ]);

    if (error) throw error;
    if (outcomeError) throw outcomeError;
    if (!field) return null;
    const data = (all ?? []).filter((row) => row.programme_group === field.field_code);

    return {
      fieldCode: field.field_code,
      verificationMethod: field.verification_method,
      rows: (data ?? []).map((row) => ({
        graduationYear: row.graduation_year,
        taxYear: row.tax_year,
        levelCode: row.level_code,
        graduates: row.graduates,
        employed: row.employed,
        medianIncomeEur: row.median_income_eur === null ? null : Number(row.median_income_eur),
      })),
    };
  },
);

// Карточка программы: из памяти сервера на CARD_MEMORY_MS (server-memo.ts).
export const getProgrammeOutcome = cache((programmeId: string, universityId: string) =>
  remember(`card-programme-outcome:${programmeId}:${universityId}`, CARD_MEMORY_MS, () => loadProgrammeOutcome(programmeId, universityId)),
);
