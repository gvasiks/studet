// Программы, на которые вуз принимает только граждан стран НАТО, ЕС и ЕАСТ.
//
// Таких в латвийском каталоге три (проверено 2026-12-26: страницы всех программ
// по кибербезопасности, кроме TSI и ViA, — их сайты закрыты для ИИ, у них смотрели
// запись NIID). Ради трёх строк таблица в базе не нужна.
// Вуз ссылается на правила кабинета министров Nr. 397 от 25.06.2025
// (https://likumi.lv/ta/id/361481, пункты 11–13: такое гражданство требуется от
// ответственного за кибербезопасность); само условие приёма — на странице вуза.
//
// Кто может поступать — условие приёма, поэтому показывается только
// подтверждённое человеком (правило 6): пока CONFIRMED_AT пуст, блока нет.
// Сверять с источником — в декабре, вместе с остальными условиями приёма.
const CONFIRMED_AT: string | null = "2026-12-26";

const LU_MASTERS = "https://www.lu.lv/en/studies/study-programmes-1/masters-study-programmes";

const SOURCES: Readonly<Record<string, string>> = {
  "lu/cybersecurity-management-en-2-years-master": `${LU_MASTERS}/cybersecurity-management-en-2-years/`,
  "lu/cybersecurity-management-en-25-years-master": `${LU_MASTERS}/cybersecurity-management-en-25-years/`,
  "lu/cybersecurity-management-en-2-years-2-master": `${LU_MASTERS}/cybersecurity-management-en-2-years-2/`,
};

export type CitizenshipLimit = { sourceUrl: string; verifiedAt: string };

export function citizenshipLimit(
  universitySlug: string,
  programmeSlug: string,
  confirmedAt: string | null = CONFIRMED_AT,
): CitizenshipLimit | null {
  const key = `${universitySlug}/${programmeSlug}`;
  if (!confirmedAt || !Object.hasOwn(SOURCES, key)) return null;
  return { sourceUrl: SOURCES[key], verifiedAt: confirmedAt };
}
