import type { Dictionary } from "@/i18n/dictionaries";
import type { Language } from "@/i18n/config";
import { enumLabel, localizedName } from "@/lib/names";

// Заголовок страницы программы для поисковой выдачи и вкладки браузера.
// «Pharmacy — Latvijas Universitāte» стояло и у бакалавриата, и у
// магистратуры, и у английской версии: так было у 513 страниц из 993
// (2026-12-13), и в выдаче их не отличить. Поэтому в заголовке всегда есть
// уровень, а язык, форма и город — только когда они не обычные: иначе
// заголовок не поместится в строку выдачи (около 60 знаков).

type Names = Parameters<typeof localizedName>[0];

export type TitledProgramme = Names & {
  degree_level: string;
  language_of_instruction: string;
  study_mode: string | null;
  city: string | null;
  university: Names;
};

// Город, который не уточняет: в нём большинство вузов страны.
const USUAL_CITIES = new Set(["riga", "vilnius", "tallinn"]);

// «Bakalaura studijas» внутри заголовка — со строчной буквы.
function lowerFirst(text: string): string {
  return text.charAt(0).toLowerCase() + text.slice(1);
}

/** «Farmācija, maģistra studijas» — без вуза. */
export function programmeTitleName(programme: TitledProgramme, dict: Dictionary, language: Language): string {
  const parts = [
    localizedName(programme, language),
    lowerFirst(enumLabel(dict.catalog.degreeLevel, programme.degree_level)),
  ];
  if (programme.language_of_instruction === "en") parts.push(dict.programme.titleInEnglish);
  if (programme.study_mode && programme.study_mode !== "full_time") {
    parts.push(lowerFirst(enumLabel(dict.catalog.studyMode, programme.study_mode)));
  }
  return parts.join(", ");
}

/** «Farmācija, maģistra studijas — Latvijas Universitāte». */
export function programmeTitle(programme: TitledProgramme, dict: Dictionary, language: Language): string {
  const university = localizedName(programme.university, language);
  const city = programme.city && !USUAL_CITIES.has(programme.city) ? enumLabel(dict.catalog.city, programme.city) : null;
  // «Ventspils Augstskola, Ventspils» — город уже в названии.
  const place = city && !university.includes(city) ? `, ${city}` : "";
  return `${programmeTitleName(programme, dict, language)} — ${university}${place}`;
}
