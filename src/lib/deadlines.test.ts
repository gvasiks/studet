import { describe, expect, it } from "vitest";
import { isPastRound, matchRounds, nextClosingRound, roundSources, sortRounds, type ApplicationRound } from "./deadlines";

const round = (overrides: Partial<ApplicationRound>): ApplicationRound => ({
  universityId: "uni-1",
  degreeLevel: null,
  languageOfInstruction: null,
  programmeSlugs: null,
  label: "round",
  opensOn: null,
  closesOn: null,
  note: null,
  sourceUrl: null,
  verifiedAt: "2026-11-22T09:55:29Z",
  ...overrides,
});

describe("matchRounds", () => {
  it("отбирает раунд другого вуза", () => {
    const rounds = [round({ universityId: "uni-2" })];
    expect(matchRounds(rounds, "uni-1", "bachelor", "en", "prog-a")).toHaveLength(0);
  });

  it("null в degree_level/language_of_instruction значит «для всех»", () => {
    const rounds = [round({})];
    expect(matchRounds(rounds, "uni-1", "bachelor", "lv", "prog-a")).toHaveLength(1);
    expect(matchRounds(rounds, "uni-1", "master", "en", "prog-a")).toHaveLength(1);
  });

  it("непустой degree_level должен совпасть точно", () => {
    const rounds = [round({ degreeLevel: "bachelor" })];
    expect(matchRounds(rounds, "uni-1", "bachelor", "lv", "prog-a")).toHaveLength(1);
    expect(matchRounds(rounds, "uni-1", "master", "lv", "prog-a")).toHaveLength(0);
  });

  it("возвращает несколько подходящих раундов сразу — пример Turība EN (Autumn + Winter intake)", () => {
    const rounds = [
      round({ label: "Autumn intake", languageOfInstruction: "en" }),
      round({ label: "Winter intake", languageOfInstruction: "en" }),
    ];
    expect(matchRounds(rounds, "uni-1", "bachelor", "en", "prog-a")).toHaveLength(2);
    expect(matchRounds(rounds, "uni-1", "bachelor", "lv", "prog-a")).toHaveLength(0);
  });
});

describe("matchRounds — срок части программ (programme_slugs)", () => {
  it("срок с перечнем программ виден только у них; null — у всех", () => {
    const rounds = [round({ label: "Agrā", programmeSlugs: ["prog-a", "prog-b"] }), round({ label: "Vasaras" })];
    expect(matchRounds(rounds, "uni-1", "bachelor", "lv", "prog-a").map((r) => r.label)).toEqual(["Agrā", "Vasaras"]);
    expect(matchRounds(rounds, "uni-1", "bachelor", "lv", "prog-c").map((r) => r.label)).toEqual(["Vasaras"]);
  });
});

describe("roundSources", () => {
  it("два окна из одного документа, подтверждённые в один день, — одна строка", () => {
    const url = "https://jk.lv/uznemsana/";
    const rounds = [round({ label: "Ziemas", sourceUrl: url }), round({ label: "Vasaras", sourceUrl: url, verifiedAt: "2026-11-22T18:00:00Z" })];
    expect(roundSources(rounds)).toEqual([{ sourceUrl: url, verifiedAt: "2026-11-22T09:55:29Z" }]);
  });

  it("разные источники — разные строки; не-http адрес ссылкой не становится", () => {
    const rounds = [round({ sourceUrl: "https://a.lv" }), round({ sourceUrl: "javascript:alert(1)" })];
    expect(roundSources(rounds).map((s) => s.sourceUrl)).toEqual(["https://a.lv/", null]);
  });
});

describe("nextClosingRound", () => {
  // туры R1MK 2027, нарочно не по порядку — база порядок не обещает
  const rounds = [
    round({ label: "3", closesOn: "2027-08-20" }),
    round({ label: "1", closesOn: "2027-07-16" }),
    round({ label: "open", closesOn: null }),
    round({ label: "2", closesOn: "2027-07-30" }),
  ];
  const at = (moment: string) => nextClosingRound(rounds, new Date(moment))?.label;

  it("берёт ближайшее закрытие, а не первое в списке", () => {
    expect(at("2027-06-01T12:00:00Z")).toBe("1");
  });

  it("в день закрытия срок ещё действует, на следующий — уже следующий тур (по Риге)", () => {
    expect(at("2027-07-16T20:00:00Z")).toBe("1"); // 23:00 в Риге
    expect(at("2027-07-16T22:00:00Z")).toBe("2"); // уже 17 июля в Риге
  });

  it("все сроки прошли — чипа нет", () => {
    expect(at("2027-09-01T12:00:00Z")).toBeUndefined();
  });
});

describe("перечень туров на странице программы", () => {
  // окна JK 2027: у летнего нет даты закрытия
  const rounds = [
    round({ label: "без дат" }),
    round({ label: "лето", opensOn: "2027-07-01" }),
    round({ label: "зима", opensOn: "2027-01-05", closesOn: "2027-02-05" }),
  ];

  it("по датам, без дат — в конце; исходный массив цел", () => {
    expect(sortRounds(rounds).map((r) => r.label)).toEqual(["зима", "лето", "без дат"]);
    expect(rounds[0].label).toBe("без дат");
  });

  it("прошедшим считается только тур с закрытием раньше сегодняшнего дня", () => {
    const later = new Date("2027-03-01T12:00:00Z");
    expect(rounds.map((r) => isPastRound(r, later))).toEqual([false, false, true]);
    expect(isPastRound(rounds[2], new Date("2027-02-05T12:00:00Z"))).toBe(false);
  });
});
