"""Черновая разметка программ по направлениям (ревью 2026-09, пункты 14
и 16) — правила по названию программы. Это ПРЕДЛОЖЕНИЕ, не факт:
подтверждает человек (programme_field.verified_at), пока не подтверждено
— направление годится только как подсказка для фильтра по интересам в
анкете, но не как основание показывать статистику доходов.

Правило возвращает УПОРЯДОЧЕННЫЙ список кандидатов — коды групп
программ из классификатора образования, по которому ИЗМ публикует
мониторинг выпускников (3 цифры, первые две — тематическая область).
Расшифровку части латвийских расширений (например 484 или 227) в
открытых данных найти не удалось, поэтому выбор между кандидатами
делается по данным: берётся первый код, который реально встречается у
этого вуза на уровне этой программы (см. choose_field), а если ни
одного нет — первый из списка, и в отчёте это видно.

Запасные кандидаты допустимы только между РАВНОЗНАЧНЫМИ кодами (481/
483/484 — всё про ИТ), но не между разными профессиями: первая версия
правил отправила стоматологию ЛУ в 721 (медицина), а бизнес-психологию
RISEBA — в 311 (экономика), потому что "первый код с данными" молча
подставлял чужую статистику. Лучше "нет данных", чем чужие зарплаты.
"""

from __future__ import annotations

import re

from graduate_outcomes import LEVEL_CODES_BY_DEGREE, OutcomeRow

# Порядок важен: срабатывает ПЕРВОЕ подходящее правило, поэтому
# специфичные случаи (например "Medicīnas inženierija") стоят раньше
# общих ("medicīna"). Регулярки применяются к строке
# "name_en | name_lv" в нижнем регистре.
RULES: list[tuple[str, list[str]]] = [
    # --- добавлено 2026-12-26: названия, которые общие правила не узнавали
    # или относили к управлению по слову «uzņēmējdarbība»
    (r"dārzkopīb|horticultur", ["621"]),
    (r"valodu un kultūru studij", ["227", "222"]),
    (r"starpdisciplinārās dabaszinātn|interdisciplinary science and technology", ["440"]),
    # --- право
    (r"pre-trial|pirmstiesas", ["380"]),
    (r"\blaw\b|tiesīb|tiesību", ["380"]),
    # --- здоровье
    (r"medicīnas inženierija|medical engineering", ["529", "522", "525"]),
    (r"biomedic", ["421", "420"]),
    (r"dental hygien|zobu higiēn", ["724"]),
    (r"health care|healthcare", ["720", "721"]),
    (r"public health|sabiedrības veselīb", ["722"]),
    # RSU «Digitālā transformācija veselības nozarē» — добавлено 2026-10-16
    (r"digital transformation in health|digitālā transformācija veselīb", ["720", "481"]),
    (r"physician assistant|ārsta palīg", ["722"]),
    (r"nutrition|uztur", ["722"]),
    (r"orthotics|prosthetics|ortoz|protēz", ["726", "725"]),
    # "sociālā rehabilitācija" (соцработа, 762) — раньше общего правила ниже,
    # иначе подстрока "rehabilitācij" молча уводила в медицинскую
    # реабилитацию (726). Найдено на выборке для подтверждения по правилу
    # (план 2026-09-21, неделя 3, пункт 01): RTU "Sociālais darbs un sociālā
    # rehabilitācija", DMK и PSMK "Sociālā rehabilitācija" были в 726.
    (r"sociālā(?:is)? rehabilit", ["762"]),
    (r"occupational therapy|physiotherap|rehabilitation|massage|ergoterap|fizioterap|rehabilitācij|masāž", ["726"]),
    (r"physical activity", ["813"]),
    (r"ārstniecīb", ["723", "721"]),
    (r"podolo[gģ]", ["726"]),
    (r"sociālā aprūpe", ["762"]),
    (r"radiolo[gģ]", ["725"]),
    (r"sterilizācij|mākslīgā asinsrite", ["725"]),
    (r"dentist|zobārst", ["724"]),
    (r"nursing|māszin|midwif|vecmāt", ["723"]),
    (r"radiograph", ["725"]),
    (r"optometr", ["726"]),
    (r"pharmac|farmāc", ["727"]),
    (r"logopēd|speech therap", ["726"]),
    (r"\bmedicine\b|medicīna\b", ["721"]),
    (r"social work|sociālais darbs|sociālais rehabilit|sociālā rehabilit|supervīzij", ["762"]),
    (r"occupational health|occupational safety|labour protection|darba aizsardzīb", ["862"]),
    # lookbehind: иначе "transporta" срабатывает как "sporta"
    (r"(?<![a-zāčēģīķļņšūž])sport", ["813"]),
    (r"cosmetolog|kosmetolo[gģ]", ["815"]),
    # --- образование
    (r"speciālā izglītība|special education", ["141", "142"]),
    (r"izglītības zinātn|education science|educational science", ["142", "141"]),
    # RTU «Digitālās izglītības tehnoloģijas» (Рига, Резекне, Лиепая) — 2026-10-16
    (r"digital education|digitālās izglītības", ["142", "481"]),
    (r"teacher|skolotāj|pedagog|pirmsskolas", ["141"]),
    # --- туризм
    (r"tourism|tūrism|hospitality|hotel|viesnīc", ["812", "811"]),
    # --- архитектура, строительство
    (r"architect|arhitekt", ["581"]),
    # LU «Spatial Planning» — 2026-10-16 (планировка территорий — как архитектура)
    (r"spatial planning|telpiskā plānošan|teritorijas plānošan", ["581"]),
    (r"geoinformat", ["443"]),
    (r"geomatic|ģeomātik", ["582", "443"]),
    (r"real estate|nekustam", ["345", "582"]),
    (r"mašīnu un aparātu", ["521"]),
    # "civil engineering" и "heat, gas" — английские названия тех же программ,
    # что "būvniecība" и "siltuma, gāzes un ūdens tehnoloģija": добавлены
    # 2026-10-10 для английского реестра РТУ, код тот же.
    (r"būves inform|inženiersistēm|būvniecīb|construction|civil engineering|building|būvuzņēm|transportbūv|siltuma, gāzes|heat, gas|heating|(?<![a-zāčēģīķļņšūž])ēku", ["582"]),
    # --- искусство и дизайн
    (r"audiovisual|film|audiovizuāl|new media|jauno mediju", ["213", "214"]),
    (r"radošās industrijas|creative industries", ["345", "214"]),
    (r"industrial design|industriālais dizains", ["214"]),
    (r"dizaina inženierija", ["521"]),
    (r"materiālu tehnoloģija un dizains|dizaina tehnoloģijas", ["542", "214"]),
    # академии искусств (LMA, LKA): у LMA все специальности в данных ИЗМ
    # лежат в 211; театр и танец у LKA — в 212. Сценография стоит до
    # общего "design", иначе "stage design" уйдёт в 214
    (r"stage design|scenograph|scenogrāf", ["211", "212"]),
    (r"interior|brand design|game design|computer game|digital visualization|visual communication|vizuālā komunikācija|dizain|\bdesign\b", ["214"]),
    (r"music|mūzik", ["212"]),
    (r"theatre|theater|teātr|\bacting\b|aktier|drama|\bdance\b|dejas|\bdirecting|režij", ["212"]),
    (r"painting|glezn|sculpture|tēlniec|ceramic|keramik|glass art|stikl|graphic art|drawing|zīmēšan|environmental art|restoration|restaurācij|curatorial|kuratori|motion\. image|^textile \|", ["211"]),
    # \bart\b без "s" пропускал "Arts" (JVLMA, LKA — докторские программы,
    # названные буквально "Arts"): между "art" и "s" нет границы слова,
    # поэтому \b не срабатывал. Обнаружено при подготовке выборки для
    # подтверждения по правилу (план 2026-09-21, неделя 3, пункт 01, отчёт
    # seed_programme_fields.py, "NO RULE MATCHED").
    # 2026-10-16: и «"Arts"» в кавычках (докторская LKA), и «Mākslas» без
    # английского названия (докторские LMA из NIID: строка « | mākslas»).
    (r"^arts?\b|\bart \|| māksla\b|\"arts\"|\| mākslas$", ["211"]),
    # --- гуманитарные
    (r"theolog|teoloģ|religio", ["221"]),
    (r"philosoph|filozof", ["226", "225"]),
    (r"history|vēstur|archeolog|archaeolog", ["224", "225"]),
    (r"latvian studies|latvistik", ["223"]),
    (r"cultural and environmental heritage|kultūras un vides mantojum|cultural heritage", ["227", "224"]),
    (r"culture management|kultūras vadīb|cultural project|kultūras projekt", ["345", "214"]),
    (r"digital humanities|digitālās humanitārās", ["222", "227"]),
    (r"digitālā kultūra", ["222", "321"]),
    (r"valodas, saziņa|language and culture|eastern european", ["227", "222", "345"]),
    (r"translat|tulkoš|terminolog|philolog|filolo[gģ]|linguist|lingvist|valodu un literatūr|european languages|eiropas valodu|language|zīmju valod", ["222"]),
    (r"anthropolog|asian|āzijas|cultural studies|kultūrvide", ["227", "314"]),
    # LKA «Culture and Arts Studies», «Intercultural Relations» — 2026-10-16
    (r"culture and arts studies|kultūras un mākslas studij", ["227", "214"]),
    (r"intercultural|starpkultūru", ["314", "227"]),
    # --- социальные науки
    (r"psycholog|psiholo[gģ]", ["313"]),
    (r"sociolog|socioloģ", ["314"]),
    (r"political|politolog", ["312"]),
    (r"international relations|starptautisk\w* attiecīb|(?<!commercial )diplomac", ["310", "312"]),
    (r"social sciences|sociālās zinātnes", ["310"]),
    (r"international economics and commercial diplomacy", ["311", "310"]),
    (r"international finance and economics", ["343", "311"]),
    (r"european business studies", ["345", "311"]),
    (r"business economics|european economics|economics and business|ekonomika un uzņēmējdarb|digital economy|circular economy", ["311", "345"]),
    # --- математика, физика, химия, биология, среда
    (r"inženiermatemāt", ["460"]),
    (r"mathematic|statistic|matemāt", ["460"]),
    (r"particle physics|daļiņu fizika|physics|fizika", ["441", "440"]),
    (r"ķīmija un ķīmijas tehnoloģija|ķīmijas tehnoloģ|chemistry, materials|ķīmija, materiālzinātne", ["524", "442"]),
    (r"biotechnolog|biotehnolo[gģ]|bioengineering|bioinženier", ["524", "421", "529"]),
    (r"chemistry|ķīmij", ["442"]),
    (r"biolog|bioloģ", ["421"]),
    (r"vides inženierija|environmental engineering", ["850", "529", "521"]),
    (r"environmental science|vides zinātn", ["850", "440"]),
    (r"geograph|ģeogrāf|geolog|ģeolog", ["443", "440"]),
    # --- финансы, учёт, маркетинг, коммуникации
    (r"financial engineering|finanšu inženier", ["343"]),
    (r"finanšu pārvaldības informācijas", ["343"]),
    (r"accounting and finance|grāmatvedīb", ["344", "343"]),
    (r"financial management|finance|finanses|finanš|banking|banku", ["343"]),
    (r"accounting|audit", ["344"]),
    (r"public relations|sabiedriskās attiecības|komunikācija un sabiedr", ["321", "342"]),
    (r"marketing|mārketing|advertising|reklām", ["342"]),
    (r"library|information management|informācijas pārvald", ["322"]),
    # --- ИТ (до общего "управление" — иначе "IT project management" уйдёт в 345)
    (r"programmēšanas speciālists|programmer|programmēšana\b|programming", ["484", "481", "483"]),
    (r"programmēšanas inženieris", ["484", "481", "483"]),
    (r"artificial intelligence|intelektuālas robotizētas|intelligent robotic|e-studiju|e-learning|virtuālā realitāte|virtual reality|realitāt|gaming|spēļoš", ["481", "483", "523"]),
    (r"cyber|kiberdrošīb", ["481", "483"]),
    (r"computer engineering|smart electronic|viedās elektronisk|electronic|elektronik|telecommunication|telekomunik|adaptron|robot|mechatronic|mehatronik|telematic|telemātik", ["523", "522", "481"]),
    (r"computer science|datorzinātn|information technolog|informācijas tehnolo[gģ]|informātik|informatics|software|datorsistēm|computer systems|data analytics|viedās datortehnolo[gģ]|savstarpēji saistītu sistēmu|information systems|informācijas sistēm|it project|biznesa informātika|sociotehnisk", ["481", "483", "484"]),
    # --- энергетика, материалы, машиностроение
    # "power system" — английское название "viedā elektroenerģētika" (РТУ,
    # "Smart Power Systems"), добавлено 2026-10-10.
    (r"electric|elektriskās iekārt|elektroenerģ|elektrotehnolo[gģ]|power system|energy|enerģ", ["522"]),
    (r"materiālzinātne un nanotehnolo[gģ]|nanotechn|materials science", ["524", "442", "543"]),
    (r"šķiedru|fibre|fiber|textile", ["542", "543"]),
    (r"materiālu inženierija|materials engineering", ["543", "524"]),
    (r"industrial engineering and management|industriālā inženierija un vadība", ["526", "521", "345"]),
    (r"laser|lāzer", ["521", "442"]),
    (r"ražošanas tehnoloģija|manufacturing", ["521", "526"]),
    (r"biosystems|biosistēm", ["621", "521"]),
    (r"food|pārtik", ["541"]),
    (r"militār|military", ["863"]),
    (r"kuģu mehānik|kuģa mehāniķ|kuģu elektro", ["525"]),
    (r"kuģa vadīšan|jūras transport|pārvadājumu organizācij", ["840"]),
    (r"autoserv", ["525"]),
    (r"aukstumtehnik|refrigerat", ["522", "521"]),
    (r"kokapstrād", ["543"]),
    (r"augkopīb|lauksaimniec|agricultur", ["621"]),
    (r"tiesisk\w* regulēj", ["380"]),
    (r"komercdarb", ["345"]),
    (r"pasākumu producēšan", ["345"]),
    (r"policij", ["861"]),
    (r"gaisa kuģ|aircraft", ["525"]),
    (r"gaisa satiksm|air traffic", ["840"]),
    (r"elektronisko iekārt", ["523"]),
    (r"aviation|aviācij|aeronaut|aerokosm|aerospace|autotransport|motor vehicle", ["525", "840"]),
    (r"machine|mašīn|mechanic|mehānika|inženiertehnika|machinery", ["521"]),
    # --- логистика и транспорт
    (r"transport and (business )?logistics|intelligent transport|telematics and logistics", ["840"]),
    (r"business logistics|uzņēmējdarbības loģistik|piegādes ķēd|supply chain", ["345", "840"]),
    (r"international trade|tirdzniec", ["341", "345", "840"]),
    (r"loģistik|logistic", ["345", "840"]),
    (r"transport", ["840"]),
    # --- безопасность
    (r"security|drošīb|border|robež|fire|ugunsdrošīb|civil protection|civilā aizsardzīb|crisis|krīz|risks", ["861", "862", "345"]),
    # --- журналистика и коммуникации (после PR и ИТ)
    (r"journalism|žurnālist|media|mediju|communicat|komunikācij|saziņ", ["321"]),
    # --- экономика
    (r"biznesa vides", ["345"]),
    # --- управление (самое общее — последним)
    (r"management|vadīb|vadīšana|vadība|administration|business|uzņēmējdarb|entrepreneur|līderīb|leadership|innovation|inovācij|quality|kvalitāt|vadībzinātn|strategic|customs|muit|regional|reģionāl|urban|pilsētu|human resource|personāl|sabiedrības pārvald", ["345"]),
    (r"economics|ekonomika|ekonomik", ["311"]),
    # --- латышские названия из добора NIID (2026-09-20): у этих программ нет
    # английского названия, и ни одно правило выше их не находило. Стоят в
    # конце: срабатывают только на то, что выше не совпало
    (r"mežzinātn|mežinženier|forestry", ["623"]),
    (r"koksn|būvzinātn", ["543", "582"]),
    (r"vide un ūdenssaimniec|vides, ūdens", ["850", "529"]),
    (r"zemes ierīcīb|mērniecīb", ["582", "443"]),
    (r"lielo datu|datu analītik", ["481", "483", "484"]),
    (r"starptautiskais bizness|international business", ["345"]),
    (r"paplašinātās kompetences māsa", ["723"]),
    (r"mākslas menedžment|arts management", ["345"]),
    (r"vides plānošan", ["850"]),
    (r"juridisk", ["380"]),
    (r"sociālais darbinieks", ["762"]),
    (r"rakstniecīb", ["222"]),
    (r"publiskā pārvald|public administration", ["345", "310"]),
    (r"komandējošā sastāva|virsnieks", ["863"]),
]

_COMPILED = [(re.compile(pattern), candidates) for pattern, candidates in RULES]


def candidates_for(name_en: str | None, name_lv: str | None) -> list[str]:
    text = f"{(name_en or '').lower()} | {(name_lv or '').lower()}"
    for pattern, candidates in _COMPILED:
        if pattern.search(text):
            return candidates
    return []


def groups_with_data(outcomes: list[OutcomeRow]) -> set[tuple[str, str, str]]:
    return {(row.university_slug, row.level_code, row.programme_group) for row in outcomes}


def choose_field(
    university_slug: str,
    degree_level: str,
    candidates: list[str],
    data: set[tuple[str, str, str]],
) -> tuple[str, bool]:
    """(код, подтверждён_ли_данными). Первый кандидат, у которого есть
    строки в данных для этого вуза на уровне этой программы; если таких
    нет — первый кандидат и False (в отчёте помечается как "нет данных":
    либо у программы мало выпускников и издатель скрыл ячейку, либо
    правило промахнулось)."""
    levels = LEVEL_CODES_BY_DEGREE.get(degree_level, [])
    for code in candidates:
        if any((university_slug, level, code) in data for level in levels):
            return code, True
    return candidates[0], False
