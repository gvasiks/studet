-- Вступительные испытания вуза — решения владельца 2026-12-05
-- (docs/checks/OWNER-QUESTIONS-2026-12-05.md, А2 и А3).
-- Применять после 20261203120000_application_round_programmes.sql.

-- А2. Набор требований может назвать испытание вуза сверх ЦЭ. Модель
-- требований описывает только ЦЭ, поэтому испытание — отдельный ключ, а не
-- предмет: в /match под программой строка «нужно ещё испытание …».
-- Первый случай — LBTU «Ainavu arhitektūra un plānošana» (рисунок, правила
-- 2027/28, Senāts 11.11.2026, Nr. 12-112). Ключ совпадает с ENTRANCE_TESTS
-- в src/lib/match.ts и pipeline/src/formula_drafts.py.
alter table programme_requirement_set
  add column entrance_test text check (entrance_test in ('drawing'));

-- У programme_requirement_set чтение выдано по колонкам (20261024120000):
-- новой колонке нужен свой grant, иначе запрос /match получит ошибку прав.
grant select (entrance_test) on programme_requirement_set to anon, authenticated;

-- А3. Чек-лист документов: новый ключ entrance_test — испытание, которое
-- проводит сам вуз (тест RISEBA для получивших образование за рубежом,
-- правила 2027/28 NT0002-43). Не документ, а шаг подачи; ключ совпадает с
-- DOCUMENT_KEYS в src/lib/foreign-documents.ts и DOCUMENTS в
-- pipeline/src/seed_document_requirements.py.
alter table foreign_document_requirement drop constraint foreign_document_requirement_document_check;

alter table foreign_document_requirement add constraint foreign_document_requirement_document_check
  check (document in (
    'passport', 'photo', 'secondary_diploma', 'bachelor_diploma', 'transcript',
    'enrolment_letter', 'english_translation', 'legalisation', 'aic_statement', 'recognition',
    'english_certificate', 'test_score', 'entrance_test', 'motivation_letter', 'cv', 'recommendation_letters',
    'criminal_record', 'minor_documents', 'proof_of_funds', 'application_fee_receipt'
  ));
