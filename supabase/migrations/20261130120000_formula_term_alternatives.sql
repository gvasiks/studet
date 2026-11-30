-- Чем можно заменить предмет слагаемого формулы (решение владельца 2026-11-30
-- «замены из PDF»).
--
-- В правилах приёма слот иностранного языка часто не только английский:
-- ЛУ — «CE angļu valodā vai CE franču valodā, vai CE vācu valodā», RSU —
-- «CE svešvalodā». Раньше слагаемое знало один предмет (subject), и человек
-- с немецким вместо английского попадал в «не хватает экзаменов».
--
-- alternatives — предметы, которые правила разрешают вместо subject (те же
-- ключи, что в formula_term.subject и dict.survey.exams.subjects). Пусто —
-- замены нет. Если сдано несколько подходящих, считается лучший результат
-- (правило вычислителя, src/lib/formula.ts). Заполняется только по
-- утверждённому PDF и после подтверждения человеком (правило 6), список и
-- цитаты — docs/checks/FOREIGN-LANGUAGE-SLOT-REVIEW.md.
--
-- Право чтения публичному ключу на эту колонку — в следующей миграции
-- (20261130130000): в базе у formula_term права выданы по колонкам.

alter table formula_term
  add column alternatives text[] not null default '{}';

alter table formula_term
  add constraint formula_term_alternatives_not_self
  check (subject is null or not (subject = any (alternatives)));
