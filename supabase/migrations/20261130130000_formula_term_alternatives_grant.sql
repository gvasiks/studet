-- Публичный ключ не видит formula_term.alternatives (проверка 2026-11-30:
-- «column formula_term.alternatives does not exist» у anon, у сервисного
-- ключа колонка есть). Значит, у этой таблицы в базе право чтения выдано по
-- колонкам, хотя в миграциях репозитория этого нет. Выдаём право на новую
-- колонку явно; если право на всю таблицу есть, строка ничего не меняет.

grant select (alternatives) on public.formula_term to anon, authenticated;

notify pgrst, 'reload schema';
