import { describe, expect, it } from "vitest";
import lv from "@/i18n/dictionaries/lv.json";
import en from "@/i18n/dictionaries/en.json";
import type { Dictionary } from "@/i18n/dictionaries";
import { programmeTitle, type TitledProgramme } from "./programme-title";

const lvDict = lv as unknown as Dictionary;
const enDict = en as unknown as Dictionary;

const base: TitledProgramme = {
  name_lv: "Farmācija",
  name_en: "Pharmacy",
  degree_level: "bachelor",
  language_of_instruction: "lv",
  study_mode: "full_time",
  city: "riga",
  university: { name_lv: "Latvijas Universitāte", name_en: "University of Latvia" },
};

describe("programmeTitle", () => {
  it("всегда называет уровень, а обычные язык, форму и город — нет", () => {
    expect(programmeTitle(base, lvDict, "lv")).toBe("Farmācija, bakalaura studijas — Latvijas Universitāte");
    expect(programmeTitle(base, enDict, "en")).toBe("Pharmacy, bachelor's studies — University of Latvia");
  });

  it("различает уровень, английскую версию, форму и город", () => {
    const versions: TitledProgramme[] = [
      base,
      { ...base, degree_level: "master" },
      { ...base, language_of_instruction: "en" },
      { ...base, study_mode: "part_time" },
      { ...base, city: "rezekne" },
    ];
    expect(new Set(versions.map((version) => programmeTitle(version, lvDict, "lv"))).size).toBe(versions.length);
    expect(programmeTitle({ ...base, language_of_instruction: "en", study_mode: "part_time" }, lvDict, "lv")).toBe(
      "Farmācija, bakalaura studijas, angļu valodā, nepilna laika — Latvijas Universitāte",
    );
  });

  it("не повторяет город, который уже есть в названии вуза", () => {
    const university = { name_lv: "Ventspils Augstskola", name_en: null };
    expect(programmeTitle({ ...base, city: "ventspils", university }, lvDict, "lv")).toBe(
      "Farmācija, bakalaura studijas — Ventspils Augstskola",
    );
  });

  it("молчит о форме обучения, если её нет", () => {
    expect(programmeTitle({ ...base, study_mode: null }, lvDict, "lv")).toBe(
      "Farmācija, bakalaura studijas — Latvijas Universitāte",
    );
  });
});
