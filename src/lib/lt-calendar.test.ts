import { describe, expect, it } from "vitest";
import { isLtRoundClosed, LT_CALENDAR, ltDeadline } from "@/lib/lt-calendar";

describe("календарь общего приёма Литвы", () => {
  it("даты идут по порядку и все из года календаря", () => {
    let previous = "";
    for (const round of LT_CALENDAR.rounds) {
      const days = [round.opensOn, round.closesOn, round.offersOn, round.contractsTo];
      expect([...days].sort()).toEqual(days);
      expect(round.opensOn > previous).toBe(true);
      previous = round.contractsTo;
      for (const day of days) expect(day.startsWith(`${LT_CALENDAR.year}-`)).toBe(true);
    }
  });

  it("закрывается в названный час по литовскому времени", () => {
    const main = LT_CALENDAR.rounds[0];
    expect(isLtRoundClosed(main, new Date("2027-07-23T10:59:00Z"))).toBe(false);
    expect(isLtRoundClosed(main, new Date("2027-07-23T11:01:00Z"))).toBe(true);
  });

  it("без часа день закрытия действует целиком", () => {
    const last = LT_CALENDAR.rounds[2];
    expect(isLtRoundClosed(last, new Date("2027-08-16T20:00:00Z"))).toBe(false);
    expect(isLtRoundClosed(last, new Date("2027-08-16T21:00:00Z"))).toBe(true);
  });

  it("чип: ближайший срок, после приёма и у других стран — ничего", () => {
    expect(ltDeadline("LT", new Date("2026-12-13T12:00:00Z"))).toBe("2027-07-23");
    expect(ltDeadline("LT", new Date("2027-08-01T12:00:00Z"))).toBe("2027-08-06");
    expect(ltDeadline("LT", new Date("2027-09-01T12:00:00Z"))).toBeNull();
    expect(ltDeadline("LV", new Date("2026-12-13T12:00:00Z"))).toBeNull();
  });
});
