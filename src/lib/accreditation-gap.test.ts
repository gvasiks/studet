import { describe, expect, it } from "vitest";
import { accreditationGap } from "./accreditation-gap";

const ON = "2026-12-27";

describe("accreditationGap", () => {
  it("истёкший срок — с датой и ссылкой на запись реестра", () => {
    const gap = accreditationGap("rnu", "computer-systems-master", null, ON);
    expect(gap?.expiredOn).toBe("2026-08-29");
    expect(gap?.sourceUrl).toBe("https://eplatforma.aika.lv/index.php?r=site%2Fprogram%2Fview&id=1423");
  });

  it("новая программа — без даты", () => {
    expect(accreditationGap("rnu", "psychology-bachelor", null, ON)).toMatchObject({ expiredOn: null });
  });

  it("без подтверждения человеком пометки нет", () => {
    expect(accreditationGap("rnu", "psychology-bachelor", null, null)).toBeNull();
  });

  it("если в базе уже действующий срок, пометки нет", () => {
    expect(accreditationGap("rnu", "psychology-bachelor", "2032-01-01", ON)).toBeNull();
  });

  it("у остальных программ пометки нет", () => {
    expect(accreditationGap("lu", "constructor", null, ON)).toBeNull();
  });
});
