import { describe, expect, it } from "vitest";
import { citizenshipLimit } from "./citizenship-limit";

describe("citizenshipLimit", () => {
  it("показывает условие с источником и датой у программы из списка", () => {
    const limit = citizenshipLimit("lu", "cybersecurity-management-en-25-years-master", "2026-12-26");
    expect(limit?.verifiedAt).toBe("2026-12-26");
    expect(limit?.sourceUrl).toMatch(/^https:\/\/www\.lu\.lv\/.*cybersecurity-management-en-25-years\/$/);
  });

  it("без подтверждения человеком условия нет", () => {
    expect(citizenshipLimit("lu", "cybersecurity-management-en-25-years-master", null)).toBeNull();
  });

  it("у остальных программ условия нет", () => {
    expect(citizenshipLimit("lu", "smart-cybersecurity-lv-master", "2026-12-26")).toBeNull();
    expect(citizenshipLimit("lu", "constructor", "2026-12-26")).toBeNull();
  });
});
