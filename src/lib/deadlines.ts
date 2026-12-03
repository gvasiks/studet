import { httpUrl } from "@/lib/application-channel";

export type ApplicationRound = {
  universityId: string;
  degreeLevel: string | null;
  languageOfInstruction: string | null;
  // слаги программ вуза, к которым относится срок; null — ко всем (миграция
  // 20261203120000: ранний приём ЛУ есть только у части программ)
  programmeSlugs: string[] | null;
  label: string;
  opensOn: string | null;
  closesOn: string | null;
  note: string | null;
  sourceUrl: string | null;
  // когда человек подтвердил срок (правило 6); публичный запрос отдаёт только подтверждённые
  verifiedAt: string;
};

// Раунд относится к программе, если университет совпадает, а
// degree_level/language_of_instruction/programme_slugs либо не заданы (= действуют
// для всех), либо совпадают с полями программы. У одной программы может
// быть несколько подходящих раундов (пример: Turība EN — Autumn и
// Winter intake одновременно) — это не ошибка, а честное отражение
// того, что подать документы можно в любое из окон.
export function matchRounds(
  rounds: ApplicationRound[],
  universityId: string,
  degreeLevel: string,
  languageOfInstruction: string,
  programmeSlug: string,
): ApplicationRound[] {
  return rounds.filter(
    (round) =>
      round.universityId === universityId &&
      (round.degreeLevel === null || round.degreeLevel === degreeLevel) &&
      (round.languageOfInstruction === null || round.languageOfInstruction === languageOfInstruction) &&
      (round.programmeSlugs === null || round.programmeSlugs.includes(programmeSlug)),
  );
}

// Источники сроков программы для строки «проверено … Источник» (правило 5):
// одна запись на пару «адрес + день проверки», в порядке появления. Адрес —
// только http(s), иначе ссылки нет (тот же httpUrl, что у «Kur pieteikties»).
export function roundSources(rounds: ApplicationRound[]): { sourceUrl: string | null; verifiedAt: string }[] {
  const seen = new Map<string, { sourceUrl: string | null; verifiedAt: string }>();
  for (const round of rounds) {
    const sourceUrl = httpUrl(round.sourceUrl);
    const key = `${sourceUrl ?? ""}|${round.verifiedAt.slice(0, 10)}`;
    if (!seen.has(key)) seen.set(key, { sourceUrl, verifiedAt: round.verifiedAt });
  }
  return [...seen.values()];
}

// Срок для чипа «до …» на карточке: ближайшее закрытие, которое ещё не прошло
// (день закрытия — включительно, по Риге). Раньше брался первый попавшийся
// раунд из базы, и после конца тура на карточке мог остаться прошедший срок
// (ревью 2026-11-29). Нет будущих сроков — чипа нет.
export function nextClosingRound(rounds: ApplicationRound[], now: Date): (ApplicationRound & { closesOn: string }) | undefined {
  return rounds
    .filter((round): round is ApplicationRound & { closesOn: string } => round.closesOn !== null && !isPastRound(round, now))
    .sort((a, b) => a.closesOn.localeCompare(b.closesOn))[0];
}

// Прошёл — только тур с известным закрытием: день закрытия ещё действует.
export function isPastRound(round: ApplicationRound, now: Date): boolean {
  // en-CA пишет день как «2027-07-16» — так же, как closesOn из базы
  const today = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Riga" }).format(now);
  return round.closesOn !== null && round.closesOn < today;
}

// Перечень на странице программы — по датам: по закрытию, а у окна без него —
// по открытию. Без обеих дат — в конце. Исходный массив не меняется.
export function sortRounds(rounds: ApplicationRound[]): ApplicationRound[] {
  const key = (round: ApplicationRound) => round.closesOn ?? round.opensOn ?? "9999";
  return [...rounds].sort((a, b) => key(a).localeCompare(key(b)));
}
