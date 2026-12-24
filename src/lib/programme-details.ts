import type { ContentLanguage, Language } from "@/i18n/config";
import { httpUrl } from "@/lib/application-channel";
// Диплом, квалификация и описание программы — чистая логика выбора, без
// обращения к базе (тот же приём, что outcomes.ts): её можно тестировать
// отдельно.
//
// Сведения приходят из двух источников и на двух языках:
//   NIID.lv — официальные латышские названия (pipeline/src/enrich_niid_details.py);
//   lu.lv   — английские страницы программ ЛУ (pipeline/src/enrich_lu_details.py);
//   aikos.smm.lt — государственный реестр Литвы, на литовском
//             (pipeline/src/sources/lt_lamabpo.py);
//   haridusportaal.edu.ee — государственный портал Эстонии, на эстонском
//             (pipeline/src/sources/ee_haridusportaal.py).
// Переводить название диплома сами мы не вправе, поэтому показываем то, что
// есть, и помечаем язык: атрибутом lang (WCAG 3.1.2) и строкой для человека.

export type ProgrammeDetailsSource = {
  degree_awarded_lv?: string | null;
  degree_awarded_en?: string | null;
  degree_awarded_lt?: string | null;
  degree_awarded_et?: string | null;
  qualification_lv?: string | null;
  diploma_document_lv?: string | null;
  description_lv?: string | null;
  description_en?: string | null;
  description_lt?: string | null;
  description_et?: string | null;
  details_source_url?: string | null;
  details_extracted_at?: string | null;
  // Латышский набор рядом с английским со страницы вуза: свой источник и дата
  // (миграция 20261214120000_programme_niid_url.sql).
  niid_url?: string | null;
  niid_extracted_at?: string | null;
};

export type ProgrammeDetails = {
  /** Язык показанных названий и описания. */
  lang: ContentLanguage;
  degree: string | null;
  qualification: string | null;
  document: string | null;
  /** Абзацы описания; пустой массив — описания нет. */
  paragraphs: string[];
  /** Сайт-источник без «www.»: «niid.lv», «lu.lv». null — адреса нет. */
  sourceHost: string | null;
  sourceUrl: string | null;
  extractedAt: string | null;
};

function splitParagraphs(text: string | null | undefined): string[] {
  if (!text) return [];
  return text
    .split(/\n\s*\n/)
    .map((paragraph) => paragraph.trim())
    .filter(Boolean);
}

/** «https://www.niid.lv/niid_search/program/543» -> «niid.lv». */
export function sourceHost(url: string | null | undefined): string | null {
  if (!url) return null;
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return null;
  }
}

// Страница программы в NIID, если программа собрана с сайта вуза: оттуда
// дополняются цена, вид финансирования и срок (pipeline/src/enrich_niid_details.py),
// поэтому на карточке нужны оба источника (правило 5 CLAUDE.md). null — страницы
// нет или программа и так собрана из NIID (тогда это её основной источник).
export function secondSourceUrl(
  record: Pick<ProgrammeDetailsSource, "niid_url" | "details_source_url"> & { source_url: string | null },
): string | null {
  const isNiid = (url: string | null | undefined) => sourceHost(url) === "niid.lv";
  if (isNiid(record.source_url)) return null;
  const url = [record.niid_url, record.details_source_url].find(isNiid);
  return httpUrl(url ?? null);
}

// У части программ есть и латышский набор (NIID), и английский (сайт вуза).
// Берётся тот, что на языке страницы; на литовской и эстонской — английский:
// его там поймут скорее, чем латышский.
export function pickDetails(record: ProgrammeDetailsSource, language: Language): ProgrammeDetails | null {
  const latvian = {
    lang: "lv" as const,
    degree: record.degree_awarded_lv ?? null,
    qualification: record.qualification_lv ?? null,
    document: record.diploma_document_lv ?? null,
    paragraphs: splitParagraphs(record.description_lv),
  };
  const english = {
    lang: "en" as const,
    degree: record.degree_awarded_en ?? null,
    qualification: null,
    document: null,
    paragraphs: splitParagraphs(record.description_en),
  };
  const lithuanian = {
    lang: "lt" as const,
    degree: record.degree_awarded_lt ?? null,
    qualification: null,
    document: null,
    paragraphs: splitParagraphs(record.description_lt),
  };
  const estonian = {
    lang: "et" as const,
    degree: record.degree_awarded_et ?? null,
    qualification: null,
    document: null,
    paragraphs: splitParagraphs(record.description_et),
  };
  const hasAny = (set: typeof latvian | typeof english | typeof lithuanian | typeof estonian) =>
    Boolean(set.degree || set.qualification || set.document || set.paragraphs.length > 0);

  // Сначала набор на языке страницы, потом английский, потом остальные.
  const all = [english, latvian, lithuanian, estonian];
  const preferred = [...all.filter((set) => set.lang === language), ...all.filter((set) => set.lang !== language)];
  const chosen = preferred.find(hasAny);
  if (!chosen) return null;

  // niid_url заполнен, только когда details_source_url занят страницей вуза.
  const fromNiid = chosen.lang === "lv" && Boolean(record.niid_url);
  const url = fromNiid ? record.niid_url : record.details_source_url;
  return {
    ...chosen,
    sourceHost: sourceHost(url),
    sourceUrl: httpUrl(url),
    extractedAt: (fromNiid ? record.niid_extracted_at : record.details_extracted_at) ?? null,
  };
}

// Срок аккредитации для показа на карточке. Дата в прошлом не показывается:
// срок берётся автоматически из NIID и с сайтов вузов и может отставать от
// новой аккредитации направления, а строка «Akreditēta līdz 31.03.2026.»
// читается как «программа без аккредитации». Вуз не вправе набирать студентов
// вне аккредитованного направления, так что прошедшая дата почти наверняка
// значит «источник устарел», а не «аккредитации нет» (решение владельца
// 2026-10-04; на тот день таких программ шесть, все у РТУ).
// Обе даты — «ГГГГ-ММ-ДД», поэтому сравниваются как строки.
export function currentAccreditation(validUntil: string | null | undefined, today: string): string | null {
  if (!validUntil) return null;
  return validUntil.slice(0, 10) >= today ? validUntil : null;
}
