-- Страница программы в NIID отдельно от страницы вуза.
--
-- У 272 программ на латышском описание и диплом взяты с английской страницы
-- вуза (details_source_url). Латышские — есть в NIID, но это другой источник
-- и другая дата чтения, а колонка для них была одна. Факт без своей ссылки и
-- даты показывать нельзя (правило 5 CLAUDE.md), поэтому у NIID теперь свои.
--
-- niid_url          — адрес страницы программы в NIID, пишет match_niid_by_name.py;
-- niid_extracted_at — когда она прочитана, пишет enrich_niid_details.py.
-- Программы, у которых страница NIID уже стоит в source_url или
-- details_source_url, не меняются.
alter table programme
  add column niid_url text,
  add column niid_extracted_at timestamptz;

-- Чтение programme выдано по колонкам (20261024120000): новым нужен свой grant.
grant select (niid_url, niid_extracted_at) on programme to anon, authenticated;
