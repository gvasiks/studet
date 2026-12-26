-- Самый длинный вариант срока обучения.
--
-- У магистратур РТУ (и у Computer Science в ЛУ) срок зависит от прошлого
-- образования: «1, 1.5 или 2 года». duration_years хранила один вариант,
-- и карточка показывала случайный. Теперь duration_years — самый короткий
-- вариант, duration_max_years — самый длинный; пусто, если срок один.
--
-- Право чтения у programme выдано по колонкам (20261024120000), поэтому
-- новой колонке оно выдаётся отдельно.
alter table public.programme
  add column if not exists duration_max_years numeric(3, 1);

grant select (duration_max_years) on public.programme to anon, authenticated;
