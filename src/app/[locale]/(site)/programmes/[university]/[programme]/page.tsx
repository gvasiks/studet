import Link from "next/link";
import type { Metadata } from "next";
import type { Dictionary } from "@/i18n/dictionaries";
import { notFound } from "next/navigation";
import { countryOf, isLocale, languageOf, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { countryProfile, hasFeature } from "@/lib/country";
import { enumLabel, getProgramme, localizedName, type Programme, type University } from "@/lib/catalog";
import { getFormula } from "@/lib/formula-queries";
import { getLtFormula } from "@/lib/lt-score-queries";
import { getLtProgrammeField } from "@/lib/lt-field-queries";
import { getLtAdmissionYear } from "@/lib/lt-admission-stat-queries";
import { getVuppYear } from "@/lib/vupp-stat-queries";
import { getLtFieldOutcome } from "@/lib/lt-field-outcome-queries";
import { getEeProgrammeField } from "@/lib/ee-field-queries";
import { admissionState, tallinnDate } from "@/lib/ee-admission";
import { getEeAdmission, getEeNextRule } from "@/lib/ee-admission-queries";
import { getEeVariants } from "@/lib/ee-variant-queries";
import { variantLines, variantTexts } from "@/lib/ee-variants";
import { getApplicationRoundsForCards } from "@/lib/deadline-queries";
import { isPastRound, matchRounds, roundSources, sortRounds } from "@/lib/deadlines";
import { getAdmissionType } from "@/lib/admission-type-queries";
import { httpUrl, matchChannel } from "@/lib/application-channel";
import { accreditationGap } from "@/lib/accreditation-gap";
import { citizenshipLimit } from "@/lib/citizenship-limit";
import { getApplicationChannels } from "@/lib/application-channel-queries";
import {
  getCountryCosts,
  getDocumentRequirements,
  getEnglishRequirements,
  getHousingCosts,
  getProgrammeFees,
} from "@/lib/foreign-cost-queries";
import { pickEnglishRequirement } from "@/lib/english-requirement";
import { currentCountryCosts, currentHousingCost } from "@/lib/foreign-costs";
import { getProgrammeOutcome } from "@/lib/outcome-queries";
import { areaCode } from "@/lib/fields";
import { currentAccreditation, pickDetails, secondSourceUrl, sourceHost } from "@/lib/programme-details";
import { employmentPercent, interpolate, OUTCOMES_SOURCE_URL, pickOutcomes } from "@/lib/outcomes";
import { BackButton } from "@/components/BackButton";
import { FavoriteButton } from "@/components/FavoriteButton";
import { LtAdmissionStats } from "@/components/LtAdmissionStats";
import { VuppAdmissionStats } from "@/components/VuppAdmissionStats";
import { LtAdmissionCalendar } from "@/components/LtAdmissionCalendar";
import { LtFieldOutcome } from "@/components/LtFieldOutcome";
import { EeAdmissionConditions } from "@/components/EeAdmissionConditions";
import { EeNextRule } from "@/components/EeNextRule";
import { ForeignCosts } from "@/components/ForeignCosts";
import { ForeignDocuments } from "@/components/ForeignDocuments";
import { ReportErrorLink } from "@/components/ReportErrorLink";
import { buildAlternates, SITE_URL } from "@/lib/site";
import { formatDate } from "@/lib/dates";
import { durationLabel } from "@/lib/duration";
import { programmeTitle } from "@/lib/programme-title";

type Params = PageProps<"/[locale]/programmes/[university]/[programme]">["params"];

export const dynamic = "force-dynamic";

async function loadProgramme(params: Params) {
  const { locale, university, programme } = await params;
  if (!isLocale(locale)) notFound();

  const record = await getProgramme(countryOf(locale), university, programme);
  if (!record) notFound();

  return { locale, record };
}

// Из реальных полей карточки, не шаблонная фраза "изучите X у нас" —
// ревью 2026-09, пункт 08. Структура предложения одна и та же для всех
// программ (иначе никак), но содержание каждый раз собирается из того,
// что реально известно об этой конкретной программе.
function buildDescription(
  record: Programme & { university: Pick<University, "name_lv" | "name_lt" | "name_et" | "name_en"> },
  dict: Dictionary,
  locale: Locale,
): string {
  const universityName = localizedName(record.university, languageOf(locale));
  const degree = enumLabel(dict.catalog.degreeLevel, record.degree_level);
  const language = enumLabel(dict.catalog.language, record.language_of_instruction);
  // Формы обучения может не быть (эстонские программы) — тогда о ней молчим.
  const mode = record.study_mode ? enumLabel(dict.catalog.studyMode, record.study_mode) : null;
  const city = record.city ? enumLabel(dict.catalog.city, record.city) : null;

  // Название — первым: без него описание было одинаковым у всех программ вуза
  // с той же ценой, а в выдаче оно стоит отдельно от заголовка.
  const parts = [`${localizedName(record, languageOf(locale))}: ${degree.toLowerCase()} — ${universityName}${city ? `, ${city}` : ""}.`];
  parts.push(`${dict.programme.language}: ${language}.${mode ? ` ${dict.programme.studyMode}: ${mode}.` : ""}`);
  if (record.tuition_fee_amount !== null) {
    parts.push(`${dict.programme.tuitionFee}: ${record.tuition_fee_amount} ${record.tuition_fee_currency}.`);
  } else if (record.funding_type) {
    parts.push(`${enumLabel(dict.catalog.funding, record.funding_type)}.`);
  }
  return parts.join(" ");
}

export async function generateMetadata({ params }: { params: Params }): Promise<Metadata> {
  const { locale, record } = await loadProgramme(params);
  const dict = await getDictionary(locale);
  const path = `/programmes/${record.university.slug}/${record.slug}`;

  return {
    // title.absolute обходит шаблон "%s — {название сайта}" из
    // [locale]/layout.tsx — тут уже есть своё "программа — вуз".
    title: { absolute: programmeTitle(record, dict, languageOf(locale)) },
    description: buildDescription(record, dict, locale),
    alternates: buildAlternates(path, locale),
  };
}

export default async function ProgrammePage({ params }: { params: Params }) {
  const { locale, record } = await loadProgramme(params);
  const dict = await getDictionary(locale);
  // Есть ли расчёт балла: у Латвии — подтверждённая формула программы, у
  // Литвы — сверенная формула общего приёма (таблицы и правила разные).
  const hasCalculatorPromise =
    countryOf(locale) === "LT" ? getLtFormula(record.id).then(Boolean) : Promise.resolve(false);
  // Направление по классификатору общего приёма — только у литовских программ.
  const ltFieldPromise = countryOf(locale) === "LT" ? getLtProgrammeField(record.id) : Promise.resolve(null);
  // Направление по ISCED-F с государственного портала — у эстонских программ.
  const eeFieldPromise = countryOf(locale) === "EE" ? getEeProgrammeField(record.id) : Promise.resolve(null);
  // Последний конкурс программы с того же портала: сроки и страница в SAIS.
  const eeAdmissionPromise = countryOf(locale) === "EE" ? getEeAdmission(record.id) : Promise.resolve(null);
  // Чем программа отличается от двойника — другой версии того же учебного плана.
  const eeVariantsPromise = countryOf(locale) === "EE" ? getEeVariants() : Promise.resolve(null);
  // Условия приёма следующего года из решения вуза (пока TalTech) — до
  // открытия конкурсов SAIS весной.
  const eeNextRulePromise = countryOf(locale) === "EE" ? getEeNextRule(record.id) : Promise.resolve(null);
  // Цифры прошлого приёма из открытого набора LAMA BPO — тоже только у Литвы.
  const ltStatsPromise = countryOf(locale) === "LT" ? getLtAdmissionYear(record.id) : Promise.resolve(null);
  // Прошлогодний конкурс с statistika.vupp.lv — у Латвии, где связь программы
  // с кодом приёма подтверждена владельцем (vupp-stat-queries.ts).
  const vuppStatsPromise = countryOf(locale) === "LV" ? getVuppYear(record.id) : Promise.resolve(null);
  // Стоимость для иностранцев — пока только Латвия (решение Р1,
  // docs/PLAN-FOREIGNERS.md). Только подтверждённые суммы.
  const foreignPromise =
    countryOf(locale) === "LV"
      ? Promise.all([
          getCountryCosts("LV"),
          getProgrammeFees(record.id),
          getHousingCosts(record.university_id),
          // чек-лист документов — у английских программ (шаг 3)
          record.language_of_instruction === "en"
            ? getDocumentRequirements(record.university_id, record.degree_level, "LV")
            : Promise.resolve([]),
          // минимум теста по английскому — тоже у английских программ (шаг 4)
          record.language_of_instruction === "en"
            ? getEnglishRequirements(record.university_id, record.degree_level)
            : Promise.resolve([]),
        ])
      : Promise.resolve(null);
  // Чек-лист документов у Литвы и Эстонии (решение 2026-11-19): без блока
  // стоимости, строки извлечены автоматически — у английских программ, как у Латвии.
  const cardCountry = countryOf(locale);
  const ltDocumentsPromise =
    (cardCountry === "LT" || cardCountry === "EE") && record.language_of_instruction === "en"
      ? getDocumentRequirements(record.university_id, record.degree_level, cardCountry)
      : Promise.resolve([]);
  const [formula, rounds, admissionType, outcome, channels, hasLtCalculator, ltField, ltStats, eeField, eeAdmission, vuppStats, foreign, ltDocuments, eeVariants, eeNextRule] =
    await Promise.all([
      getFormula(record.id),
      getApplicationRoundsForCards(),
      getAdmissionType(record.university_id),
      getProgrammeOutcome(record.id, record.university_id),
      getApplicationChannels(record.university_id),
      hasCalculatorPromise,
      ltFieldPromise,
      ltStatsPromise,
      eeFieldPromise,
      eeAdmissionPromise,
      vuppStatsPromise,
      foreignPromise,
      ltDocumentsPromise,
      eeVariantsPromise,
      eeNextRulePromise,
    ]);
  const variantNotes = variantLines(eeVariants?.[record.id], variantTexts(dict.catalog));
  // Действующий это конкурс или прошлый приём — по сроку (ee-admission.ts).
  const eeAdmissionState = eeAdmission ? admissionState(eeAdmission, new Date()) : null;
  const eeSaisUrl = httpUrl(eeAdmission?.saisUrl);
  const eeAdmissionSourceUrl = httpUrl(eeAdmission?.sourceUrl);
  // Что стало с выпускниками: у Литвы — показатели направления на этой
  // ступени по всей стране (у Латвии — блок ниже, по направлению в вузе).
  const ltOutcome = ltField ? await getLtFieldOutcome(record.degree_level, ltField.fieldCode) : null;
  // Блок стоимости для иностранцев — у английских программ (их ищут
  // иностранцы) и у любой программы с подтверждённой платой для групп ЕС / не ЕС.
  const foreignCosts = foreign ? currentCountryCosts(foreign[0], new Date()) : [];
  const foreignFees = foreign ? foreign[1] : [];
  // Общежитие вуза — отдельной строкой, в итог не входит (шаг 1 плана).
  const foreignHousing = foreign ? currentHousingCost(foreign[2], new Date()) : null;
  const showForeignCosts =
    ((foreignCosts.length > 0 || foreignHousing !== null) && record.language_of_instruction === "en") ||
    foreignFees.length > 0;
  const foreignDocuments = foreign ? foreign[3] : ltDocuments;
  const foreignEnglish = foreign ? pickEnglishRequirement(foreign[4], record.id) : null;
  // Где подать документы: только подтверждённая человеком запись вуза для
  // этого уровня (или для всех уровней). Нет записи — блока нет.
  const channel = matchChannel(channels, record.university_id, record.degree_level);
  const channelUrl = httpUrl(channel?.url);
  const channelSourceUrl = httpUrl(channel?.sourceUrl);
  const recordSourceUrl = httpUrl(record.source_url);
  const niidSourceUrl = secondSourceUrl(record);
  // У страны с общим приёмом (Литва) канал один на все программы каталога:
  // каждая взята из списка общего приёма. Человек эту запись не
  // подтверждает (отступление от правила 6 только для Литвы), поэтому под
  // блоком — пометка об автоматическом извлечении, дата, когда программа
  // была в списке, и ссылка на список. Без даты блока нет (правило 5).
  const generalAdmission = record.details_extracted_at ? countryProfile(countryOf(locale)).generalAdmission : null;
  // Блок "что стало с выпускниками" (пункт 14 ревью) — только при
  // подтверждённом направлении программы, см. outcome-queries.ts.
  const outcomeSnapshots = outcome ? pickOutcomes(outcome.rows, record.degree_level, new Date().getFullYear()) : [];
  const applicationRounds = sortRounds(
    matchRounds(rounds, record.university_id, record.degree_level, record.language_of_instruction, record.slug),
  );
  const now = new Date();
  // Пункт 06 ревью 2026-09: без формулы карточка молчала одинаково и
  // там, где формулу ещё не собрали, и там, где конкурсного балла нет
  // в принципе (8 из 14 вузов — все частные). Если тип отбора
  // подтверждён и это не конкурсный балл — показываем объяснение вместо
  // тишины; если неизвестен или сам конкурсный балл — поведение прежнее
  // (пусто, пока формулу не собрали и не подтвердили).
  let noCompetitiveScoreReason: string | null = null;
  if (!formula && admissionType && admissionType.selectionType !== "competitive_score") {
    noCompetitiveScoreReason = dict.programme.selectionTypes[admissionType.selectionType];
  }

  const language = languageOf(locale);
  const name = localizedName(record, language);
  const universityName = localizedName(record.university, language);
  // прошедшая дата не показывается — см. currentAccreditation
  const accreditation = currentAccreditation(record.accreditation_valid_until, new Date().toISOString().slice(0, 10));
  const gap = accreditationGap(record.university.slug, record.slug, accreditation);
  const citizenship = citizenshipLimit(record.university.slug, record.slug);
  const pageUrl = `${SITE_URL}/${locale}/programmes/${record.university.slug}/${record.slug}`;

  // Course + provider (CollegeOrUniversity) — ревью 2026-09, пункт 08.
  // Держим схему минимальной и корректной, а не максималистской:
  // study_mode ("full_time"/"part_time"/"distance") — это не то же
  // самое, что schema.org courseMode ("online"/"onsite"/"blended"),
  // натягивать одно на другое значило бы публиковать неверные данные
  // ради галочки "разметка есть" — hasCourseInstance сюда сознательно
  // не пошёл.
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Course",
    name,
    description: buildDescription(record, dict, locale),
    url: pageUrl,
    inLanguage: record.language_of_instruction,
    provider: {
      "@type": "CollegeOrUniversity",
      name: universityName,
      ...(httpUrl(record.university.website_url) ? { sameAs: httpUrl(record.university.website_url) } : {}),
    },
    ...(record.tuition_fee_amount !== null
      ? {
          offers: {
            "@type": "Offer",
            price: record.tuition_fee_amount,
            priceCurrency: record.tuition_fee_currency,
          },
        }
      : {}),
  };

  // Диплом и описание есть не у всех программ: у взятых из NIID и
  // найденных там по названию — латышские, у ЛУ — английские, у остальных
  // их нет вовсе (см. src/lib/programme-details.ts).
  const details = pickDetails(record, language);

  return (
    <main className="page-container py-8 sm:py-12">
      <div className="surface mx-auto max-w-3xl p-6 sm:p-10">
      {/* «<» экранируется: названия собраны с сайтов вузов, и «</script>» в
          одном из них закрыл бы тег раньше времени (аудит 2026-10-04). */}
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, "\\u003c") }} />
      <BackButton fallbackHref={`/${locale}/programmes`} label={dict.programme.back} />

      <p className="mt-4 text-sm text-zinc-500">{universityName}</p>
      <div className="flex items-start justify-between gap-3">
        <h1 className="mt-1 text-3xl font-bold tracking-tighter text-zinc-900">{name}</h1>
        <FavoriteButton
          country={countryOf(locale)}
          programmeId={record.id}
          addLabel={dict.favorites.add}
          removeLabel={dict.favorites.remove}
          size={22}
          className="mt-1"
        />
      </div>
      {variantNotes.map((note) => (
        <p key={note} className="mt-1 text-sm text-zinc-600">
          {note}
        </p>
      ))}

      <dl className="mt-8 grid grid-cols-1 gap-x-6 gap-y-4 sm:grid-cols-2">
        <Fact label={dict.programme.degreeLevel} value={enumLabel(dict.catalog.degreeLevel, record.degree_level)} />
        <Fact
          label={dict.programme.language}
          value={enumLabel(dict.catalog.language, record.language_of_instruction)}
        />
        {record.study_mode && (
          <Fact label={dict.programme.studyMode} value={enumLabel(dict.catalog.studyMode, record.study_mode)} />
        )}
        {record.duration_years !== null && (
          <Fact
            label={dict.programme.duration}
            value={durationLabel(record.duration_years, language, { one: dict.catalog.yearOne, many: dict.catalog.years }, record.duration_max_years)}
            note={record.duration_max_years !== null ? dict.programme.durationVaries : undefined}
          />
        )}
        {record.city && <Fact label={dict.programme.city} value={enumLabel(dict.catalog.city, record.city)} />}
        {/* Название направления — как в официальном списке, на литовском:
            язык значения помечен (WCAG 3.1.2). */}
        {ltField && (
          <Fact
            label={dict.programme.studyField}
            value={`${ltField.fieldName} (${ltField.groupName})`}
            valueLang="lt"
          />
        )}
        {/* То же у эстонских программ: название — как на государственном портале. */}
        {eeField && (
          <Fact
            label={dict.programme.studyField}
            value={`${eeField.fieldName} (${eeField.broadName})`}
            valueLang="et"
          />
        )}
        {/* Пусто — источник не сообщает (литовские программы); строку не показываем. */}
        {record.funding_type && (
          <Fact label={dict.programme.funding} value={enumLabel(dict.catalog.funding, record.funding_type)} />
        )}
        {record.tuition_fee_amount !== null && (
          <Fact
            label={dict.programme.tuitionFee}
            value={`${record.tuition_fee_amount} ${record.tuition_fee_currency}`}
          />
        )}
        {record.budget_places !== null && (
          <Fact label={dict.programme.budgetPlaces} value={String(record.budget_places)} />
        )}
        {accreditation && (
          <Fact label={dict.programme.accreditation} value={formatDate(accreditation, language)} />
        )}
      </dl>

      {/* Аккредитации нет: от неё зависит, признает ли государство диплом. */}
      {gap && (
        <section className="mt-8 rounded-2xl bg-amber-50 p-4" aria-labelledby="accreditation-gap">
          <h2 id="accreditation-gap" className="font-semibold text-amber-900">
            {gap.expiredOn ? dict.programme.accreditationExpiredTitle : dict.programme.accreditationNoneTitle}
          </h2>
          <p className="mt-1 text-amber-900">
            {gap.expiredOn
              ? dict.programme.accreditationExpiredText.replace(
                  "{date}.",
                  formatDate(gap.expiredOn, language).replace(/\.?$/, "."),
                )
              : dict.programme.accreditationNoneText}{" "}
            {dict.programme.accreditationDiploma}
          </p>
          <p className="mt-2 text-xs leading-relaxed text-amber-900">
            {dict.catalog.verifiedPrefix} {formatDate(gap.checkedAt, language).replace(/\.?$/, ".")}{" "}
            <a href={gap.sourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
              {dict.catalog.sourceLinkLabel}
            </a>
          </p>
        </section>
      )}

      {/* Условие вуза по гражданству: стоит сразу под фактами, до цены для
          иностранцев, — иначе человек узнает о нём последним. */}
      {citizenship && (
        <section className="mt-8 rounded-2xl bg-amber-50 p-4" aria-labelledby="citizenship-limit">
          <h2 id="citizenship-limit" className="font-semibold text-amber-900">
            {dict.programme.citizenshipTitle}
          </h2>
          <p className="mt-1 text-amber-900">{dict.programme.citizenshipText}</p>
          <p className="mt-2 text-xs leading-relaxed text-amber-900">
            {dict.catalog.verifiedPrefix} {formatDate(citizenship.verifiedAt, language).replace(/\.?$/, ".")}{" "}
            <a href={citizenship.sourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
              {dict.catalog.sourceLinkLabel}
            </a>
          </p>
        </section>
      )}

      {/* Диплом, квалификация и описание (комментарий владельца к
          USER-STORIES, 2026-09-30) — из NIID.lv или со страницы вуза. Это
          не поля правила 6: человек их не подтверждает, поэтому под блоком
          всегда стоит пометка об автоматическом извлечении, дата и ссылка
          на источник (правило 5). Названия официальные, мы их не
          переводим: язык значения помечен атрибутом lang (WCAG 3.1.2), а
          если он не совпадает с языком страницы — ещё и словами. */}
      {details && (
        <section className="mt-8">
          {(details.degree || details.qualification || details.document) && (
            <>
              <h2 className="text-xs uppercase tracking-wide text-zinc-500">{dict.programme.detailsTitle}</h2>
              <dl className="mt-3 grid grid-cols-1 gap-x-6 gap-y-4 sm:grid-cols-2" lang={details.lang}>
                {details.degree && (
                  <Fact label={dict.programme.degreeAwarded} value={details.degree} labelLang={language} />
                )}
                {details.qualification && (
                  <Fact label={dict.programme.qualification} value={details.qualification} labelLang={language} />
                )}
                {details.document && (
                  <Fact label={dict.programme.diplomaDocument} value={details.document} labelLang={language} />
                )}
              </dl>
            </>
          )}

          {details.paragraphs.length > 0 && (
            <>
              <h2 className="mt-8 text-xs uppercase tracking-wide text-zinc-500">{dict.programme.aboutTitle}</h2>
              <div className="mt-3 space-y-3 leading-relaxed text-zinc-800" lang={details.lang}>
                {details.paragraphs.map((paragraph, index) => (
                  <p key={index}>{paragraph}</p>
                ))}
              </div>
            </>
          )}

          <p className="mt-4 text-xs leading-relaxed text-zinc-500">
            {details.lang !== language &&
              `${
                {
                  lv: dict.programme.contentInLatvian,
                  en: dict.programme.contentInEnglish,
                  lt: dict.programme.contentInLithuanian,
                  et: dict.programme.contentInEstonian,
                }[details.lang]
              } `}
            {interpolate(dict.programme.detailsSource, {
              source: details.sourceHost ?? "",
              date: details.extractedAt ? formatDate(details.extractedAt, language) : "",
            })}
            {details.sourceUrl && (
              <>
                {" "}
                <a href={details.sourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
                  {interpolate(dict.programme.fullDescriptionLink, { source: details.sourceHost ?? "" })}
                </a>
              </>
            )}
          </p>
        </section>
      )}

      <section className="mt-8">
        <h2 className="text-xs uppercase tracking-wide text-zinc-500">{dict.programme.deadlinesTitle}</h2>
        {/* Эстония: последний конкурс программы с государственного портала.
            Срок, который ещё не прошёл, показан как действующий, со ссылкой на
            подачу; прошедший — как факт о прошлом приёме (решение владельца
            2026-10-13). Человек эти даты не подтверждает — под ними пометка
            об автоматическом извлечении, дата и источник (правило 5). */}
        {eeAdmission && eeAdmissionState !== "undated" ? (
          <>
            {eeAdmissionState === "current" ? (
              <>
                <p className="mt-2 text-zinc-900">
                  {eeAdmission.opensAt
                    ? interpolate(dict.programme.deadlinesCurrentFrom, {
                        from: tallinnDate(eeAdmission.opensAt, language),
                        to: tallinnDate(eeAdmission.closesAt!, language),
                      })
                    : interpolate(dict.programme.deadlinesCurrent, { to: tallinnDate(eeAdmission.closesAt!, language) })}
                </p>
                {eeSaisUrl && (
                  <p className="mt-2">
                    <a href={eeSaisUrl} target="_blank" rel="noopener noreferrer" className="font-medium text-zinc-900 underline">
                      {interpolate(dict.programme.applyLink, { host: sourceHost(eeSaisUrl) ?? "" })}
                    </a>
                  </p>
                )}
              </>
            ) : (
              <>
                <p className="mt-2 text-zinc-700">
                  {interpolate(dict.programme.deadlinesPast, { date: tallinnDate(eeAdmission.closesAt!, language) })}
                </p>
                {/* Ссылка — только если страница конкурса прочитана: страницы
                    старых конкурсов SAIS удаляет, и ссылка вела бы на ошибку. */}
                {eeSaisUrl && eeAdmission.title !== null && (
                  <p className="mt-2">
                    <a href={eeSaisUrl} target="_blank" rel="noopener noreferrer" className="text-zinc-900 underline">
                      {interpolate(dict.programme.previousAdmissionLink, { host: sourceHost(eeSaisUrl) ?? "" })}
                    </a>
                  </p>
                )}
              </>
            )}
            <p className="mt-2 text-xs leading-relaxed text-zinc-500">
              {interpolate(dict.programme.detailsSource, {
                source: sourceHost(eeAdmission.sourceUrl) ?? "",
                date: tallinnDate(eeAdmission.extractedAt, language),
              })}
              {eeAdmissionSourceUrl && (
                <>
                  {" "}
                  <a href={eeAdmissionSourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
                    {dict.catalog.sourceLinkLabel}
                  </a>
                </>
              )}
            </p>
          </>
        ) : generalAdmission ? (
          <LtAdmissionCalendar dict={dict} language={language} now={now} />
        ) : applicationRounds.length > 0 ? (
          <ul className="mt-2 space-y-1 text-zinc-900">
            {applicationRounds.map((round) => (
              <li key={round.label}>
                {round.label}
                {(round.opensOn || round.closesOn) && (
                  <>
                    {": "}
                    {round.opensOn && `${dict.programme.deadlinesOpens} ${formatDate(round.opensOn, language)}`}
                    {round.opensOn && round.closesOn && " "}
                    {round.closesOn && `${dict.programme.deadlinesCloses} ${formatDate(round.closesOn, language)}`}
                  </>
                )}
                {isPastRound(round, now) && <span className="text-zinc-500"> ({dict.programme.deadlinesRoundClosed})</span>}
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-2 text-zinc-500">{dict.programme.deadlinesNotAvailable}</p>
        )}
        {/* Дата проверки и источник рядом со сроками — правило 5. Окна одного
            вуза обычно из одного документа и подтверждены разом: одна строка
            на каждую пару «источник + дата проверки», а не на каждое окно. */}
        {!(eeAdmission && eeAdmissionState !== "undated") && applicationRounds.length > 0 && (
          <>
            {roundSources(applicationRounds).map(({ sourceUrl, verifiedAt }) => (
              <p key={`${sourceUrl}-${verifiedAt}`} className="mt-2 text-xs leading-relaxed text-zinc-500">
                {dict.catalog.verifiedPrefix} {formatDate(verifiedAt, language).replace(/\.?$/, ".")}
                {sourceUrl && (
                  <>
                    {" "}
                    <a href={sourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
                      {dict.catalog.sourceLinkLabel}
                    </a>
                  </>
                )}
              </p>
            ))}
          </>
        )}
      </section>

      {eeNextRule && <EeNextRule dict={dict} language={language} next={eeNextRule} />}

      {eeAdmission && eeAdmissionState && (
        <EeAdmissionConditions dict={dict} language={language} admission={eeAdmission} state={eeAdmissionState} />
      )}

      {channel && (
        <section className="mt-8">
          <h2 className="text-xs uppercase tracking-wide text-zinc-500">{dict.programme.applyTitle}</h2>
          <p className="mt-2 text-zinc-900">{dict.programme.applyTypes[channel.channelType]}</p>
          {channelUrl && (
            <p className="mt-2">
              <a href={channelUrl} target="_blank" rel="noopener noreferrer" className="font-medium text-zinc-900 underline">
                {interpolate(dict.programme.applyLink, { host: sourceHost(channelUrl) ?? "" })}
              </a>
            </p>
          )}
          {/* Дата проверки и источник рядом с фактом — правило 5. */}
          <p className="mt-2 text-xs leading-relaxed text-zinc-500">
            {dict.programme.applyNote} {dict.catalog.verifiedPrefix}{" "}
            {/* латышская дата сама кончается точкой — вторую не ставим */}
            {formatDate(channel.verifiedAt, language).replace(/\.?$/, ".")}
            {channelSourceUrl && (
              <>
                {" "}
                <a href={channelSourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
                  {dict.catalog.sourceLinkLabel}
                </a>
              </>
            )}
          </p>
        </section>
      )}

      {!channel && generalAdmission && (
        <section className="mt-8">
          <h2 className="text-xs uppercase tracking-wide text-zinc-500">{dict.programme.applyTitle}</h2>
          <p className="mt-2 text-zinc-900">{dict.programme.applyTypes.unified_portal}</p>
          <p className="mt-2">
            <a
              href={generalAdmission.url}
              target="_blank"
              rel="noopener noreferrer"
              className="font-medium text-zinc-900 underline"
            >
              {interpolate(dict.programme.applyLink, { host: sourceHost(generalAdmission.url) ?? "" })}
            </a>
          </p>
          <p className="mt-2 text-xs leading-relaxed text-zinc-500">
            {dict.programme.applyNote}{" "}
            {interpolate(dict.programme.detailsSource, {
              source: sourceHost(generalAdmission.sourceUrl) ?? "",
              date: formatDate(record.details_extracted_at!, language),
            })}{" "}
            <a href={generalAdmission.sourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
              {dict.catalog.sourceLinkLabel}
            </a>
          </p>
        </section>
      )}

      {showForeignCosts && (
        <ForeignCosts
          dict={dict}
          language={language}
          costs={foreignCosts}
          fees={foreignFees}
          housing={foreignHousing}
          permitHref={hasFeature(locale, "studentPermit") ? `/${locale}/student-permit` : null}
        />
      )}

      {(foreignDocuments.length > 0 || foreignEnglish) && (
        <ForeignDocuments
          dict={dict}
          language={language}
          universitySlug={record.university.slug}
          degreeLevel={record.degree_level}
          items={foreignDocuments}
          english={foreignEnglish}
          allHref={hasFeature(locale, "studentDocuments") ? `/${locale}/student-documents` : null}
        />
      )}

      {ltStats && <LtAdmissionStats dict={dict} language={language} stats={ltStats} />}

      {vuppStats && <VuppAdmissionStats dict={dict} language={language} stats={vuppStats} />}

      {ltOutcome && (
        <LtFieldOutcome dict={dict} language={language} degreeLevel={record.degree_level} outcome={ltOutcome} />
      )}

      {(formula || hasLtCalculator) && (
        <Link
          href={`/${locale}/programmes/${record.university.slug}/${record.slug}/calculator`}
          className="mt-8 inline-block w-fit rounded-full bg-brand px-5 py-2.5 text-sm font-medium text-white hover:bg-brand-dark"
        >
          {dict.calculator.title}
        </Link>
      )}

      {noCompetitiveScoreReason && <p className="mt-8 text-sm text-zinc-600">{noCompetitiveScoreReason}</p>}

      {outcome && outcomeSnapshots.length > 0 && (
        <section className="mt-8">
          <h2 className="text-xs uppercase tracking-wide text-zinc-500">{dict.outcomes.title}</h2>
          <p className="mt-2 text-sm text-zinc-600">
            {interpolate(dict.outcomes.scope, {
              university: universityName,
              field: enumLabel(dict.fields.areas, areaCode(outcome.fieldCode)),
              code: outcome.fieldCode,
              level: enumLabel(dict.outcomes.levels, record.degree_level),
            })}
          </p>
          <ul className="mt-3 space-y-3">
            {outcomeSnapshots.map((snapshot) => (
              <li key={snapshot.graduationYear} className="text-zinc-900">
                <p className="text-sm font-medium">
                  {interpolate(dict.outcomes.cohort, { year: snapshot.graduationYear, taxYear: snapshot.taxYear })}
                </p>
                <p>
                  {interpolate(dict.outcomes.employed, {
                    employed: snapshot.employed,
                    graduates: snapshot.graduates,
                    percent: employmentPercent(snapshot),
                  })}
                </p>
                {snapshot.medianIncomeEur !== null ? (
                  <p>
                    {interpolate(dict.outcomes.median, {
                      amount: Math.round(snapshot.medianIncomeEur).toLocaleString(language),
                    })}
                  </p>
                ) : (
                  // У докторов доходы не публикуются вовсе — причина другая,
                  // чем "меньше 30 занятых", поэтому там строку не показываем.
                  record.degree_level !== "doctoral" && (
                    <p className="text-sm text-zinc-500">{dict.outcomes.incomeHidden}</p>
                  )
                )}
              </li>
            ))}
          </ul>
          <p className="mt-3 text-xs text-zinc-500">{dict.outcomes.caveat}</p>
          {/* Привязка "программа -> направление" подтверждена ПРАВИЛОМ
              (план 2026-09-21, пункт 01), не проверена по этой конкретной
              программе вручную — цифры выпускников настоящие (ИЗМ/ЦСУ),
              но группа, к которой их привязали, может неточно совпасть
              с этой самой программой. */}
          {outcome.verificationMethod === "rule" && (
            <p className="mt-1 text-xs text-zinc-500">{dict.outcomes.fieldAutomatic}</p>
          )}
          <p className="mt-1 text-xs text-zinc-500">
            <a href={OUTCOMES_SOURCE_URL} target="_blank" rel="noopener noreferrer" className="underline">
              {dict.outcomes.source}
            </a>
          </p>
        </section>
      )}

      <p className="mt-8 rounded-xl bg-amber-50 px-4 py-3 text-sm text-amber-900">
        {record.verified_at
          ? `${dict.catalog.verifiedPrefix} ${formatDate(record.verified_at, language)}`
          : dict.catalog.unverifiedLabel}
        {recordSourceUrl && (
          <>
            {" "}
            <a
              href={recordSourceUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="underline"
            >
              {dict.catalog.sourceLinkLabel}
            </a>
          </>
        )}
        {niidSourceUrl && (
          <>
            {" · "}
            <a href={niidSourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
              NIID.lv
            </a>
          </>
        )}
      </p>

      <ReportErrorLink dict={dict} programmeName={name} universityName={universityName} pageUrl={pageUrl} />
    </div>
    </main>
  );
}

// labelLang — когда значение на одном языке (lang у всего <dl>), а подпись
// на языке страницы: блок с латышскими названиями диплома на /en.
function Fact({
  label,
  value,
  labelLang,
  valueLang,
  note,
}: {
  label: string;
  value: string;
  note?: string;
  labelLang?: string;
  valueLang?: string;
}) {
  return (
    <div>
      <dt className="text-xs uppercase tracking-wide text-zinc-500" lang={labelLang}>
        {label}
      </dt>
      <dd className="mt-1 text-zinc-900" lang={valueLang}>
        {value}
        {note && <span className="mt-1 block text-xs text-zinc-600">{note}</span>}
      </dd>
    </div>
  );
}
