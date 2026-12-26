// Действующие программы, у которых в официальном реестре AIKA нет аккредитации:
// срок закончился или программа новая и в лист аккредитации ещё не включена.
//
// Список — accreditation-gaps.json, правится руками; сверка с реестром —
// pipeline/src/check_accreditation.py (раз в месяц и перед выпуском).
// Без аккредитованного направления вуз не может выдать государственно
// признанный диплом — это пояснение самого реестра на странице программы.
//
// Пометка задевает вуз, поэтому показывается только подтверждённой человеком:
// пока CONFIRMED_AT пуст, её нет. Дата на карточке — день сверки с реестром.
import gaps from "./accreditation-gaps.json";

const CONFIRMED_AT: string | null = "2026-12-27";

const PROGRAMMES: Readonly<Record<string, { registryId: number; expiredOn: string | null }>> = gaps.programmes;

export type AccreditationGap = { expiredOn: string | null; sourceUrl: string; checkedAt: string };

// currentAccreditation — действующий срок из базы, если он есть: сборщик уже
// увидел новую аккредитацию, а список ещё не поправлен, — тогда пометки нет.
export function accreditationGap(
  universitySlug: string,
  programmeSlug: string,
  currentAccreditation: string | null,
  confirmedAt: string | null = CONFIRMED_AT,
): AccreditationGap | null {
  const key = `${universitySlug}/${programmeSlug}`;
  if (!confirmedAt || currentAccreditation || !Object.hasOwn(PROGRAMMES, key)) return null;
  const { registryId, expiredOn } = PROGRAMMES[key];
  return {
    expiredOn,
    sourceUrl: `https://eplatforma.aika.lv/index.php?r=site%2Fprogram%2Fview&id=${registryId}`,
    checkedAt: gaps.checkedAt,
  };
}
