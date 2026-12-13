// Сроки общего приёма Литвы. Календарь один на страну: каждая программа
// литовского каталога взята из списка LAMA BPO, вуз и программа на даты не
// влияют. Поэтому это не строки application_round (там срок принадлежит вузу и
// виден только после подтверждения человеком), а один документ на год.
//
// Человек эти даты не подтверждает (отступление от правила 6 только для
// Литвы) — на карточке стоит пометка об автоматическом извлечении.
//
// Раз в год, в декабре: сверить со страницей sourceUrl и переписать целиком.

export type LtRoundKey = "main" | "additional1" | "additional2";

export type LtRound = {
  key: LtRoundKey;
  opensOn: string;
  closesOn: string;
  /** Час закрытия, если он назван; null — день закрытия действует целиком. */
  closesTime: string | null;
  /** Приглашения — в этот день, не позже 10:00. */
  offersOn: string;
  contractsTo: string;
  contractsTime: string;
};

export const LT_CALENDAR = {
  year: 2027,
  sourceUrl: "https://lamabpo.lt/pirmosios-pakopos-ir-vientisosios-studijos/priemimo-datos/",
  extractedOn: "2026-12-13",
  rounds: [
    {
      key: "main",
      opensOn: "2027-06-01",
      closesOn: "2027-07-23",
      closesTime: "14:00",
      offersOn: "2027-07-28",
      contractsTo: "2027-07-30",
      contractsTime: "16:00",
    },
    {
      key: "additional1",
      opensOn: "2027-08-03",
      closesOn: "2027-08-06",
      closesTime: "12:00",
      offersOn: "2027-08-10",
      contractsTo: "2027-08-12",
      contractsTime: "12:00",
    },
    {
      key: "additional2",
      opensOn: "2027-08-13",
      closesOn: "2027-08-16",
      closesTime: null,
      offersOn: "2027-08-19",
      contractsTo: "2027-08-20",
      contractsTime: "16:00",
    },
  ] as readonly LtRound[],
  // Вступительные экзамены — только у программ, где они есть.
  entranceExams: {
    springRegistrationFrom: "2027-03-01",
    springRegistrationTo: "2027-03-12",
    springFrom: "2027-03-15",
    springTo: "2027-03-31",
    mainFrom: "2027-06-11",
    mainTo: "2027-07-20",
  },
} as const;

// Все сроки — летние, а летом в Литве UTC+3; сдвиг записан прямо, чтобы не
// считать часовой пояс.
export function isLtRoundClosed(round: LtRound, now: Date): boolean {
  return now.getTime() > new Date(`${round.closesOn}T${round.closesTime ?? "23:59:59"}+03:00`).getTime();
}

// День для чипа «до …» в каталоге и «Сохранённых»: ближайшее ещё не прошедшее
// закрытие. Программа другой страны или приём закончен — чипа нет.
export function ltDeadline(country: string, now: Date): string | null {
  if (country !== "LT") return null;
  return LT_CALENDAR.rounds.find((round) => !isLtRoundClosed(round, now))?.closesOn ?? null;
}
