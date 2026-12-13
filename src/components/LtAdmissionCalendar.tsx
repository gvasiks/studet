import type { Language } from "@/i18n/config";
import type { Dictionary } from "@/i18n/dictionaries";
import { formatDate } from "@/lib/dates";
import { isLtRoundClosed, LT_CALENDAR } from "@/lib/lt-calendar";
import { interpolate } from "@/lib/outcomes";
import { sourceHost } from "@/lib/programme-details";

// Сроки подачи на карточке литовской программы: календарь общего приёма,
// один для всех программ (src/lib/lt-calendar.ts). Серверный компонент.
export function LtAdmissionCalendar({ dict, language, now }: { dict: Dictionary; language: Language; now: Date }) {
  const text = dict.ltCalendar;
  const day = (value: string) => formatDate(value, language);
  const exams = LT_CALENDAR.entranceExams;

  return (
    <>
      <p className="mt-2 text-sm text-zinc-600">{interpolate(text.scope, { year: LT_CALENDAR.year })}</p>
      <ul className="mt-3 space-y-3">
        {LT_CALENDAR.rounds.map((round) => (
          <li key={round.key}>
            <p className="text-zinc-900">
              <span className="font-medium">{text.rounds[round.key]}</span>
              {": "}
              {dict.programme.deadlinesOpens} {day(round.opensOn)} {dict.programme.deadlinesCloses} {day(round.closesOn)}
              {round.closesTime && `, ${round.closesTime}`}
              {isLtRoundClosed(round, now) && <span className="text-zinc-500"> ({dict.programme.deadlinesRoundClosed})</span>}
            </p>
            <p className="mt-0.5 text-sm text-zinc-600">
              {interpolate(text.after, {
                offers: day(round.offersOn),
                contracts: `${day(round.contractsTo)}, ${round.contractsTime}`,
              })}
            </p>
          </li>
        ))}
      </ul>
      <p className="mt-3 text-sm leading-relaxed text-zinc-600">
        {interpolate(text.exams, {
          registrationFrom: day(exams.springRegistrationFrom),
          registrationTo: day(exams.springRegistrationTo),
          springFrom: day(exams.springFrom),
          springTo: day(exams.springTo),
          mainFrom: day(exams.mainFrom),
          mainTo: day(exams.mainTo),
        })}
      </p>
      <p className="mt-2 text-sm leading-relaxed text-zinc-600">{text.nonEu}</p>
      {/* Дата и источник рядом со сроками — правило 5. */}
      <p className="mt-2 text-xs leading-relaxed text-zinc-500">
        {interpolate(text.source, { source: sourceHost(LT_CALENDAR.sourceUrl) ?? "", date: day(LT_CALENDAR.extractedOn) })}{" "}
        <a href={LT_CALENDAR.sourceUrl} target="_blank" rel="noopener noreferrer" className="underline">
          {dict.catalog.sourceLinkLabel}
        </a>
      </p>
    </>
  );
}
