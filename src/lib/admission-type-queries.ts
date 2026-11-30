import { CARD_MEMORY_MS, remember } from "@/lib/server-memo";
import { cache } from "react";
import { supabase } from "@/lib/supabase";

export type SelectionType = "competitive_score" | "entrance_exam" | "open_admission" | "interview";

export type AdmissionTypeRecord = {
  selectionType: SelectionType;
};

// Гейт на verified_at в самом запросе — тот же паттерн, что и
// getFormula()/getApplicationRounds(). Дублируется RLS-политикой
// university_admission_type_public_read (supabase/migrations/
// 20260917205948_university_admission_type.sql).
const loadAdmissionType = cache(
  async (universityId: string): Promise<AdmissionTypeRecord | null> => {
    const { data, error } = await supabase
      .from("university_admission_type")
      .select("selection_type")
      .eq("university_id", universityId)
      .not("verified_at", "is", null)
      .maybeSingle();

    if (error) throw error;
    if (!data) return null;

    return { selectionType: data.selection_type as SelectionType };
  },
);

// Карточка программы: из памяти сервера на CARD_MEMORY_MS (server-memo.ts).
export const getAdmissionType = cache((universityId: string) =>
  remember(`card-admission-type:${universityId}`, CARD_MEMORY_MS, () => loadAdmissionType(universityId)),
);
