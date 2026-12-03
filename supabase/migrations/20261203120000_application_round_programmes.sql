-- Срок подачи только для части программ вуза (решение владельца 2026-12-03:
-- «Да, сделай» — ранний приём ЛУ показывать только на карточках семи программ,
-- где он есть).
--
-- Раньше срок относился к вузу целиком (с уточнением по уровню и языку). У ЛУ
-- ранний приём 01.03–10.03.2027 есть только у программ с «formula agrajā
-- uzņemšanā» (п. 1.1.4 правил 2027/28), и на остальных карточках он вводил в
-- заблуждение.
--
-- programme_slugs — слаги программ этого вуза (programme.slug), к которым
-- относится срок. NULL — ко всем программам вуза, как раньше. Слаги, а не id:
-- снимок подтверждений (docs/backups/verified-facts.json) хранит устойчивые
-- ключи, и id после пересоздания базы были бы другими.

alter table application_round
  add column programme_slugs text[];

alter table application_round
  add constraint application_round_programme_slugs_not_empty
  check (programme_slugs is null or cardinality(programme_slugs) > 0);

-- У application_round право чтения выдано по колонкам (миграция
-- 20261024120000_hide_service_columns.sql): новой колонке — своё право.
grant select (programme_slugs) on public.application_round to anon, authenticated;

notify pgrst, 'reload schema';
