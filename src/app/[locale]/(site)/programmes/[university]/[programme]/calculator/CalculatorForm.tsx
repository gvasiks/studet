"use client";

import { useMemo, useState } from "react";
import { Input, Radio, RadioGroup } from "@heroui/react";
import { countryOf, languageOf, type Locale } from "@/i18n/config";
import type { Dictionary } from "@/i18n/dictionaries";
import { isGradeTerm, parseGrade, parseNonNegative, parsePercent } from "@/lib/exam-input";
import {
  calculateScore,
  extraKey,
  type ExamLevel,
  type ExamResult,
  type FormulaGate,
  type FormulaTerm,
  lineFormula,
  otherExamSubjects,
  termSubjects,
} from "@/lib/formula";
import { interpolate } from "@/lib/outcomes";
import { lineLabel, subjectLabel, termLabel } from "@/lib/term-labels";
import { formatDate } from "@/lib/dates";
import { useTrackOnce } from "@/components/Analytics";
import { Providers } from "@/app/[locale]/providers";
import { formatPoints } from "@/lib/numbers";
import { HEROUI_FIELD_CLASSES } from "@/lib/field-text";
import { isLvExamInput, useSessionExams } from "@/lib/exam-session";
import { ClearExamsButton } from "@/components/ClearExamsButton";

const LEVELS: ExamLevel[] = ["augstakais", "optimalais", "vispaarigais"];

// Уровень экзамена не выбирается за человека (решение владельца 2026-10-16):
// раньше по умолчанию стоял «augstākais» (×1,00), и кто сдавал
// оптимальный уровень и не переключил, видел завышенный балл. null — не выбран.
type SubjectInput = { percent: string; level: ExamLevel | null };
const EMPTY_INPUT: SubjectInput = { percent: "", level: null };

function CalculatorFormForm({
  dict,
  terms,
  gates,
  levelCoefficients,
  sourceUrl,
  verifiedAt,
  rulesYear,
  coefficientSource,
  locale,
}: {
  dict: Dictionary;
  terms: FormulaTerm[];
  gates: FormulaGate[];
  levelCoefficients: Record<ExamLevel, number>;
  sourceUrl: string | null;
  verifiedAt: string | null;
  // учебный год правил приёма; null — год не назван в документе
  rulesYear: { from: number; to: number } | null;
  // источник коэффициентов уровня (MK Nr. 846); null — не Латвия
  coefficientSource: { sourceUrl: string | null; verifiedAt: string | null } | null;
  locale: Locale;
}) {
  const formulaSubjects = useMemo(
    // замены (немецкий вместо английского) — отдельными полями сразу после предметов формулы
    () => [...new Set(terms.filter((t) => t.kind === "ce").flatMap((t) => termSubjects(t)))],
    [terms],
  );
  // Слагаемые с заменами — пояснение под полями: «Aizstājami eksāmeni: …».
  const interchangeable = useMemo(
    () => terms.filter((t) => t.kind === "ce" && (t.alternatives?.length ?? 0) > 0).map((t) => termSubjects(t)),
    [terms],
  );
  // Остальные экзамены — только если формула берёт «средний % по всем CE».
  const otherSubjects = useMemo(() => otherExamSubjects(terms, Object.keys(dict.survey.exams.subjects)), [terms, dict]);
  const subjects = useMemo(() => [...formulaSubjects, ...otherSubjects], [formulaSubjects, otherSubjects]);
  // certificate/entrance_exam — формула может нести несколько таких
  // слагаемых сразу (RTU Rīgas Biznesa skola: тест английского +
  // собеседование + тест математики — три разных числа), различаются
  // по extraKey (kind + subject-метка испытания).
  const extraTerms = useMemo(
    () => terms.filter((t) => t.kind === "certificate" || t.kind === "entrance_exam"),
    [terms],
  );
  // Экзамен обязателен, если хотя бы одно его слагаемое не помечено
  // «ja nav …, tad 0» (optional) — то же правило, что в match.ts. У слагаемого
  // с заменами обязательна группа: хватит любого одного её предмета.
  const requiredGroups = useMemo(
    () => terms.filter((t) => t.kind === "ce" && t.subject && !t.optional).map((t) => termSubjects(t)),
    [terms],
  );

  // Экзамены — общие с «Kur var iestāties» и живут во вкладке
  // (exam-session.ts): перешёл на карточку программы и вернулся — ввод на
  // месте. Вступительные испытания и аттестат у каждой программы свои,
  // поэтому они — только в памяти этой страницы.
  const [inputs, setInputs, clearInputs] = useSessionExams(countryOf(locale), subjects, EMPTY_INPUT, isLvExamInput);
  const emptyExtras = useMemo(() => Object.fromEntries(extraTerms.map((term) => [extraKey(term), ""])), [extraTerms]);
  const [extraInputs, setExtraInputs] = useState<Record<string, string>>(emptyExtras);
  const anyFilled =
    subjects.some((subject) => inputs[subject].percent !== "" || inputs[subject].level !== null) ||
    Object.values(extraInputs).some((value) => value !== "");

  const parsedSubjects = subjects.map((subject) => ({ subject, parsed: parsePercent(inputs[subject].percent) }));
  const parsedExtras = extraTerms.map((term) => {
    const key = extraKey(term);
    return { term, key, parsed: (isGradeTerm(term) ? parseGrade : parseNonNegative)(extraInputs[key]) };
  });

  const examResults: ExamResult[] = parsedSubjects.flatMap(({ subject, parsed }) =>
    parsed.state === "ok" && inputs[subject].level !== null
      ? [{ subject, percent: parsed.value, level: inputs[subject].level as ExamLevel }]
      : [],
  );
  // Процент введён, а уровень не выбран — такой экзамен в расчёт не идёт.
  const needsLevel = parsedSubjects
    .filter(({ subject, parsed }) => parsed.state === "ok" && inputs[subject].level === null)
    .map(({ subject }) => subjectLabel(dict, subject));
  const extras: Record<string, number> = {};
  for (const { key, parsed } of parsedExtras) {
    if (parsed.state === "ok") extras[key] = parsed.value;
  }

  // Итог показывается, только когда введено всё обязательное и нет полей с
  // ошибкой. Раньше при пустом поле выводилось «0.00» или сумма без одного
  // экзамена — число, неотличимое от настоящего результата (аудит
  // 2026-10-04, пункт 2).
  const missing = [
    ...[...new Map(requiredGroups.map((group) => [group.join("|"), group])).values()]
      .filter((group) =>
        group.every((subject) => parsedSubjects.find((item) => item.subject === subject)?.parsed.state === "empty"),
      )
      .map((group) => group.map((subject) => subjectLabel(dict, subject)).join(" / ")),
    ...parsedExtras
      .filter(({ term, parsed }) => parsed.state === "empty" && !term.optional)
      .map(({ term }) => termLabel(dict, term)),
  ];
  const hasInvalid =
    parsedSubjects.some(({ parsed }) => parsed.state === "invalid") ||
    parsedExtras.some(({ parsed }) => parsed.state === "invalid");
  const result =
    missing.length === 0 && needsLevel.length === 0 && !hasInvalid
      ? calculateScore(terms, gates, examResults, levelCoefficients, extras)
      : null;
  // аналитика: балл показан (сам балл и оценки в событие не попадают)
  useTrackOnce("calculator_result_shown", result !== null);

  // Поле одного экзамена: и предметы формулы, и остальные сданные.
  function renderSubject({ subject, parsed }: (typeof parsedSubjects)[number]) {
    const invalid = parsed.state === "invalid";
    const errorId = `calculator-error-${subject}`;
    return (
      <div key={subject} className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <span className="w-40 shrink-0 text-sm font-medium text-zinc-700">
          {subjectLabel(dict, subject)}
        </span>
        {/* Текстовое поле, а не type="number": так запятая в «72,5» не
            теряется в браузере с английской локалью, а разбор — наш
            (exam-input.ts). inputMode даёт цифровую клавиатуру на телефоне. */}
        <Input
          type="text"
          inputMode="decimal"
          maxLength={6}
          size="sm"
          className="w-24"
          classNames={HEROUI_FIELD_CLASSES}
          // Видимый <span> рядом — не <label>, программно ни с чем
          // не связан; без aria-label скринридер объявил бы просто
          // "edit text" без указания предмета (ревью 2026-09,
          // пункт 15: "читаются ли подписи к полям калькулятора").
          aria-label={subjectLabel(dict, subject)}
          aria-describedby={invalid ? errorId : undefined}
          isInvalid={invalid}
          value={inputs[subject].percent}
          onValueChange={(value) =>
            setInputs((prev) => ({ ...prev, [subject]: { ...prev[subject], percent: value } }))
          }
          endContent={<span className="text-zinc-500">%</span>}
        />
        <RadioGroup
          orientation="horizontal"
          size="sm"
          aria-label={subjectLabel(dict, subject)}
          value={inputs[subject].level}
          onValueChange={(value) =>
            setInputs((prev) => ({ ...prev, [subject]: { ...prev[subject], level: value as ExamLevel } }))
          }
        >
          {LEVELS.map((level) => (
            <Radio key={level} value={level}>
              {dict.calculator.levels[level]}
            </Radio>
          ))}
        </RadioGroup>
        {invalid && (
          <p id={errorId} className="basis-full text-sm text-red-700">
            {dict.calculator.invalidPercent}
          </p>
        )}
      </div>
    );
  }

  return (
    <div className="mt-8">
      <div className="space-y-5">
        {parsedSubjects.slice(0, formulaSubjects.length).map(renderSubject)}
        {interchangeable.map((group) => (
          <p key={group.join("|")} className="text-sm text-zinc-600">
            {interpolate(dict.calculator.alternativesNote, {
              list: group.map((subject) => subjectLabel(dict, subject)).join(" / "),
            })}
          </p>
        ))}
        {parsedExtras.map(({ term, key, parsed }) => {
          const invalid = parsed.state === "invalid";
          const errorId = `calculator-error-${key}`;
          return (
            <div key={key} className="flex flex-wrap items-center gap-x-4 gap-y-2">
              <span className="w-40 shrink-0 text-sm font-medium text-zinc-700">{termLabel(dict, term)}</span>
              {/* Без верхней границы: у разных вузов эти слагаемые на разных
                  сырых шкалах — ЛУ где-то (5×100=500) даёт вход 0–100, а где-то
                  (0,4×1000=400) — 0–1000. Единого ограничения нет;
                  исключение — оценки 1–10 (isGradeTerm). */}
              <Input
                type="text"
                inputMode="decimal"
                maxLength={8}
                size="sm"
                className="w-24"
                classNames={HEROUI_FIELD_CLASSES}
                aria-label={termLabel(dict, term)}
                aria-describedby={invalid ? errorId : undefined}
                isInvalid={invalid}
                value={extraInputs[key]}
                onValueChange={(value) => setExtraInputs((prev) => ({ ...prev, [key]: value }))}
              />
              {invalid && (
                <p id={errorId} className="basis-full text-sm text-red-700">
                  {isGradeTerm(term) ? dict.calculator.invalidGrade : dict.calculator.invalidNumber}
                </p>
              )}
            </div>
          );
        })}
        {otherSubjects.length > 0 && (
          <fieldset className="space-y-5 border-t border-zinc-200 pt-5">
            <legend className="pr-3 text-sm font-semibold text-zinc-900">{dict.calculator.otherExamsTitle}</legend>
            <p className="text-sm text-zinc-600">{dict.calculator.otherExamsHint}</p>
            {parsedSubjects.slice(formulaSubjects.length).map(renderSubject)}
          </fieldset>
        )}
      </div>

      {anyFilled && (
        <div className="mt-5">
          <ClearExamsButton
            label={dict.match.clearResults}
            onClear={() => {
              clearInputs();
              setExtraInputs(emptyExtras);
            }}
          />
        </div>
      )}

      <div className="mt-8 rounded-xl bg-zinc-50 p-6">
        {/* Итог, подсказка «не хватает…» и предупреждение о пороге меняются
            без перехода фокуса — экранный диктор узнаёт о них из живой
            области (WCAG 2.2, 4.1.3). Разбор по слагаемым — вне её, иначе
            он зачитывался бы целиком на каждое изменение. */}
        <div role="status" aria-live="polite" aria-atomic="true">
          <p className="text-sm text-zinc-500">{dict.calculator.totalLabel}</p>
          {result ? (
            <>
              <p className="text-4xl font-bold tracking-tighter text-zinc-900">{formatPoints(result.total, languageOf(locale))}</p>
              {result.failedGates.length > 0 && (
                <p className="mt-4 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-800">{dict.calculator.gateWarning}</p>
              )}
            </>
          ) : (
            <>
              <p className="text-4xl font-bold tracking-tighter text-zinc-500" aria-hidden="true">
                —
              </p>
              <p className="mt-2 text-sm text-zinc-700">
                {hasInvalid
                  ? dict.calculator.fixInvalid
                  : missing.length > 0
                    ? interpolate(dict.calculator.incomplete, { list: missing.join(", ") })
                    : interpolate(dict.calculator.chooseLevel, { list: needsLevel.join(", ") })}
              </p>
            </>
          )}
        </div>

        {result && (
          <dl className="mt-4 space-y-1 text-sm text-zinc-600">
            {result.lines.map((line, index) => (
              <div key={index} className="flex justify-between">
                <dt>{lineLabel(dict, line)}</dt>
                <dd className="text-right tabular-nums">
                  {line.input === null && line.term.optional ? (
                    // необязательное слагаемое не введено — не «0,00», а пояснение
                    <span className="text-zinc-500">{dict.calculator.optionalSkipped}</span>
                  ) : (
                    <>
                      {/* как получились баллы слагаемого: «72 % × 0,75 × 1,5 =» */}
                      {lineFormula(line, languageOf(locale)) && (
                        <span className="mr-1.5 text-zinc-500">{lineFormula(line, languageOf(locale))} =</span>
                      )}
                      {formatPoints(line.points, languageOf(locale))}
                    </>
                  )}
                </dd>
              </div>
            ))}
          </dl>
        )}
      </div>

      <p className="mt-6 rounded-xl bg-amber-50 px-4 py-3 text-sm text-amber-900">
        {rulesYear && (
          <>
            {interpolate(dict.calculator.rulesYear, { from: String(rulesYear.from), to: String(rulesYear.to) })}{" "}
          </>
        )}
        {verifiedAt
          ? `${dict.catalog.verifiedPrefix} ${formatDate(verifiedAt, languageOf(locale))}`
          : dict.catalog.unverifiedLabel}
        {sourceUrl && (
          <>
            {" "}
            <a href={sourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
              {dict.catalog.sourceLinkLabel}
            </a>
          </>
        )}
      </p>
      {coefficientSource && (
        <p className="mt-3 text-xs leading-relaxed text-zinc-600">
          {dict.calculator.levelCoefficientsSource}{" "}
          {coefficientSource.verifiedAt
            ? // латышская дата уже кончается точкой («21.11.2026.»)
              `${dict.catalog.verifiedPrefix} ${formatDate(coefficientSource.verifiedAt, languageOf(locale))}`.replace(/\.?$/, ".")
            : dict.calculator.levelCoefficientsUnverified}
          {coefficientSource.sourceUrl && (
            <>
              {" "}
              <a href={coefficientSource.sourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
                {dict.calculator.levelCoefficientsLink}
              </a>
            </>
          )}
        </p>
      )}
      <p className="mt-4 text-xs text-zinc-500">{dict.calculator.disclaimer}</p>
    </div>
  );
}

// Провайдер HeroUI — только вокруг интерактивной формы, а не во всей
// раскладке: публичные страницы без HeroUI не должны грузить его код
// (правило 4 CLAUDE.md; замер 2026-10-16 — 4–7 КБ сжатого кода на каждой странице).
export function CalculatorForm(props: React.ComponentProps<typeof CalculatorFormForm>) {
  return (
    <Providers>
      <CalculatorFormForm {...props} />
    </Providers>
  );
}
