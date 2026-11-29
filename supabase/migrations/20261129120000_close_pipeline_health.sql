-- Сводка прогонов конвейера (pipeline_health) закрыта от публичного ключа.
--
-- Её на сайте читала только внутренняя страница /verification, а она закрыта
-- решением владельца 2026-10-24 (адрес отдаёт 404, её очередь закрыта
-- миграцией 20261024120000). Остался один читатель — сторож
-- check_pipeline_health.py, у него сервисный ключ.
--
-- Заодно view читает таблицу в правах того, кто спрашивает
-- (security_invoker), а не владельца: сервисный ключ RLS обходит и так, а
-- советник безопасности Supabase перестанет помечать её как
-- security_definer_view (проверка 2026-11-16, замечание 7).
--
-- Вернуть страницу /verification — выдать обратно select на этот view и
-- вернуть ему права владельца (security_invoker = false).

alter view public.pipeline_health set (security_invoker = true);
revoke select on public.pipeline_health from anon, authenticated;
