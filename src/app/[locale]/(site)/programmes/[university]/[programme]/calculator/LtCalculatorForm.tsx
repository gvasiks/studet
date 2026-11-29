"use client";

import { useMemo } from "react";
import { Input, Radio, RadioGroup } from "@heroui/react";
import { countryOf, languageOf, type Locale } from "@/i18n/config";
import type { Dictionary } from "@/i18n/dictionaries";
import { LtScoreBreakdown } from "@/components/LtScoreBreakdown";
import { parsePercent } from "@/lib/exam-input";
import { ltInputSubjects, ltScore, MIN_COUNTED_SCORE, type LtComponent, type LtExams } from "@/lib/lt-score";
import { interpolate } from "@/lib/outcomes";
import { formatDate } from "@/lib/dates";
import { useTrackOnce } from "@/components/Analytics";
import { Providers } from "@/app/[locale]/providers";
import { HEROUI_FIELD_CLASSES } from "@/lib/field-text";
import { isLtExamInput, useSessionExams } from "@/lib/exam-session";
import { ClearExamsButton } from "@/components/ClearExamsButton";

// Страница официального калькулятора LAMA BPO — туда ведём за
// дополнительными баллами и за окончательным расчётом.
const OFFICIAL_CALCULATOR = "https://lamabpo.lt/pirmosios-pakopos-ir-vientisosios-studijos/konkursinio-balo-skaiciuokle/";

// Предметы с двумя курсами: общий курс (B) считается с понижением.
const TWO_COURSE_SUBJECTS = new Set(["lithuanian", "mathematics"]);

// Курс не выбирается за человека (как уровень в латвийских формах, решение
// владельца 2026-10-16).
type SubjectInput = { score: string; course: "A" | "B" | null };
const EMPTY_INPUT: SubjectInput = { score: "", course: null };

// Литовский расчёт балла. Формула общая на страну и приходит из базы уже
// сверенной (см. src/lib/lt-score-queries.ts); сам расчёт — src/lib/lt-score.ts.
// Оценки считаются в браузере и никуда не отправляются — как в латвийском
// калькуляторе; помнит их только эта вкладка (exam-session.ts), общие с
// литовским «куда я прохожу».
function LtCalculatorFormForm({
  dict,
  locale,
  components,
  admissionYear,
  sourceUrl,
  checkedAt,
}: {
  dict: Dictionary;
  locale: Locale;
  components: LtComponent[];
  admissionYear: number;
  sourceUrl: string | null;
  checkedAt: string;
}) {
  const text = dict.ltCalculator;
  const language = languageOf(locale);
  const subjects = useMemo(() => ltInputSubjects(components), [components]);
  const [inputs, setInputs, clearInputs] = useSessionExams(countryOf(locale), subjects, EMPTY_INPUT, isLtExamInput);
  const anyFilled = subjects.some((subject) => inputs[subject].score !== "");

  const label = (subject: string) => text.subjects[subject as keyof typeof text.subjects] ?? subject;

  const parsed = subjects.map((subject) => {
    const number = parsePercent(inputs[subject].score);
    // Оценку ниже 30 официальный калькулятор для экзаменов этого года не
    // принимает — здесь это такая же ошибка ввода, а не «ноль баллов».
    const invalid = number.state === "invalid" || (number.state === "ok" && number.value < MIN_COUNTED_SCORE);
    return { subject, number, invalid };
  });
  const hasInvalid = parsed.some((item) => item.invalid);
  // Оценка введена, а курс не выбран — итог не показывается: балл без этого
  // экзамена выглядел бы настоящим.
  const needsCourse = parsed
    .filter(
      ({ subject, number, invalid }) =>
        TWO_COURSE_SUBJECTS.has(subject) && number.state === "ok" && !invalid && inputs[subject].course === null,
    )
    .map(({ subject }) => label(subject));
  const exams: LtExams = Object.fromEntries(
    parsed
      .filter((item) => item.number.state === "ok" && !item.invalid)
      .map((item) => [
        item.subject,
        { score: (item.number as { value: number }).value, course: inputs[item.subject].course ?? undefined },
      ]),
  );
  const hasAny = Object.keys(exams).length > 0;
  const result = hasAny && !hasInvalid && needsCourse.length === 0 ? ltScore(components, exams) : null;
  // аналитика: балл показан (сам балл и оценки в событие не попадают)
  useTrackOnce("calculator_result_shown", result !== null);

  const number = (value: number) => value.toLocaleString(language, { minimumFractionDigits: 2, maximumFractionDigits: 2 });

  return (
    <div className="mt-6">
      <p className="text-sm leading-relaxed text-zinc-600">{text.intro}</p>

      <div className="mt-6 space-y-5">
        {parsed.map(({ subject, invalid }) => {
          const errorId = `lt-calculator-error-${subject}`;
          return (
            <div key={subject} className="flex flex-wrap items-center gap-x-4 gap-y-2">
              <span className="w-48 shrink-0 text-sm font-medium text-zinc-700">{label(subject)}</span>
              {/* Текстовое поле, а не type="number" — по той же причине, что в
                  латвийском калькуляторе: запятая не теряется, разбор наш. */}
              <Input
                type="text"
                inputMode="decimal"
                maxLength={5}
                size="sm"
                className="w-24"
                classNames={HEROUI_FIELD_CLASSES}
                aria-label={label(subject)}
                aria-describedby={invalid ? errorId : undefined}
                isInvalid={invalid}
                value={inputs[subject].score}
                onValueChange={(value) => setInputs((prev) => ({ ...prev, [subject]: { ...prev[subject], score: value } }))}
              />
              {TWO_COURSE_SUBJECTS.has(subject) && (
                <RadioGroup
                  orientation="horizontal"
                  size="sm"
                  aria-label={`${label(subject)} — ${text.courseLabel}`}
                  value={inputs[subject].course}
                  onValueChange={(value) =>
                    setInputs((prev) => ({ ...prev, [subject]: { ...prev[subject], course: value as "A" | "B" } }))
                  }
                >
                  <Radio value="A">{text.courseA}</Radio>
                  <Radio value="B">{text.courseB}</Radio>
                </RadioGroup>
              )}
              {invalid && (
                <p id={errorId} className="basis-full text-sm text-red-700">
                  {text.invalid}
                </p>
              )}
            </div>
          );
        })}
      </div>

      {anyFilled && (
        <div className="mt-5">
          <ClearExamsButton label={dict.match.clearResults} onClear={clearInputs} />
        </div>
      )}

      <div className="mt-8 rounded-xl bg-zinc-50 p-6">
        {/* Итог и подсказка меняются без перехода фокуса — экранный диктор
            узнаёт о них из живой области (WCAG 2.2, 4.1.3). Разбор — вне её. */}
        <div role="status" aria-live="polite" aria-atomic="true">
          <p className="text-sm text-zinc-500">{text.totalLabel}</p>
          {result ? (
            <p className="text-4xl font-bold tracking-tighter text-zinc-900">{number(result.total)}</p>
          ) : (
            <>
              <p className="text-4xl font-bold tracking-tighter text-zinc-500" aria-hidden="true">
                —
              </p>
              <p className="mt-2 text-sm text-zinc-700">{hasInvalid
                  ? dict.calculator.fixInvalid
                  : needsCourse.length > 0
                    ? interpolate(text.chooseCourse, { list: needsCourse.join(", ") })
                    : text.empty}</p>
            </>
          )}
        </div>

        {result && (
          <>
            <h2 className="mt-5 text-xs uppercase tracking-wide text-zinc-500">{text.breakdownTitle}</h2>
            <div className="mt-2">
              <LtScoreBreakdown dict={dict} language={language} components={components} items={result.items} />
            </div>
          </>
        )}
      </div>

      <p className="mt-6 rounded-xl bg-amber-50 px-4 py-3 text-sm leading-relaxed text-amber-900">
        {text.extrasNote}{" "}
        <a href={OFFICIAL_CALCULATOR} target="_blank" rel="noopener noreferrer" className="underline">
          {text.officialLink}
        </a>
      </p>
      <p className="mt-4 text-xs leading-relaxed text-zinc-500">
        {interpolate(text.rulesNote, { year: String(admissionYear) })}{" "}
        {interpolate(text.checkedNote, { date: formatDate(checkedAt, language) })}{" "}
        {sourceUrl && (
          <a href={sourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
            {text.sourceLink}
          </a>
        )}
      </p>
      <p className="mt-2 text-xs leading-relaxed text-zinc-500">{text.decidedBy}</p>
    </div>
  );
}

// Провайдер HeroUI — только вокруг интерактивной формы, а не во всей
// раскладке: публичные страницы без HeroUI не должны грузить его код
// (правило 4 CLAUDE.md; замер 2026-10-16 — 4–7 КБ сжатого кода на каждой странице).
export function LtCalculatorForm(props: React.ComponentProps<typeof LtCalculatorFormForm>) {
  return (
    <Providers>
      <LtCalculatorFormForm {...props} />
    </Providers>
  );
}
