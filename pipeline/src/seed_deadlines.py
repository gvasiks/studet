"""Разовая загрузка дедлайнов подачи — ревью 2026-09, пункт 04. Как и
seed_formulas.py: находит существующий university по slug и кладёт для
него application_round; verified_at везде NULL, подтверждает только
человек через Supabase Studio (правило 6 CLAUDE.md).

Живьём проверено 2026-09-17, что реально опубликовано:

- ЛУ (lu.lv/gribustudet/uznemsanas-kartiba/pamatstudijas/): "Šobrīd
  uzņemšana uz 2026./2027. akadēmiskā gada rudens semestri ir
  noslēgusies! Informācija par 2027./2028. akadēmiskā gada uzņemšanu
  tiks papildināta." — календаря на 2027/2028 нет, страница прямо это
  говорит.
- РТУ (rtu.lv/.../pieteiksanas-bakalaura-limena-studijam): "Līdz
  14. augustam turpinās uzņemšana..." без указания года — похоже на не
  до конца обновлённую страницу прошлого цикла, не факт, на который
  можно сослаться.
- Turība, латышский трек (turiba.lv/lv/uznemsana): даты даны на
  2026./2027. gadu (reģistrācija no 2026-01-05, līgumi no 2026-07-06) —
  тоже прошлый цикл, не 2027/2028.

Ни одно из трёх НЕ даёт дату, актуальную для сезона, к которому готовится
январский релиз 2027 — не потому что искали плохо, а потому что ни один
из вузов пока не опубликовал 2027./2028. gada календарь (сентябрь —
слишком рано, тот же разрыв, что и с таблицей коэффициентов ЛУ в
seed_formulas.py). Даты CLAUDE.md ("9–20 июля 2027", "Turība 5 января")
— это ориентир из бизнес-анализа, не подтверждённый источником факт;
использовать их здесь как правило 5 CLAUDE.md запрещает. Повторить
проверку ближе к делу (ноябрь-декабрь 2026) — тогда это и войдёт в
годовой цикл конвейера.

Единственное, что оказалось пригодно уже сейчас — международный (EN)
трек Turība: там расписание не привязано к учебному году, а
представляет собой два повторяющихся окна приёма (turiba.lv/en/admission/admission,
раздел INTAKES, проверено 2026-09-17). Год не указан вообще — значит
не устареет к январю 2027 само по себе.

Juridiskā koledža (добавлено 2026-11-22): правила приёма 2027./2028. на
jk.lv/uznemsana/uznemsana/uznemsanas-noteikumi/ (JK Dome 29.10.2026, prot.
Nr. 3-01/142; копия — docs/source-documents/juridiska-koledza/
uznemsanas-noteikumi-2027-28.html) — «ZIEMAS UZŅEMŠANA: Dokumentus pieņemam
no 2027. gada 5. janvāra līdz 5.februārim», «VASARAS UZŅEMŠANA: Dokumentus
pieņemam no 2027. gada 1. jūlija» (даты окончания летнего приёма нет — в базе
пусто). Надпись — на языке источника, как названия программ.

R1MK (добавлено 2026-11-28): правила приёма 2027./2028. на странице
rmk1.lv/lv/studiju-iespejas/ieraksts/pirma-limena-profesionalas-augstakas-
izglitibas-uznemsanas-noteikumi/ (lēmums 05.11.2026 Nr. 33; копия —
docs/source-documents/r1mk/uznemsanas-noteikumi-2027-28.html), п. 5:
документы электронно с 28.06.2027, лично с 05.07.2027, до 20.08.2027; три тура
(п. 5.3.1–5.3.3) — каждый тур отдельной записью, оговорка про подачу лично —
в первом туре.

PSMK (добавлено 2026-12-02): правила приёма 2027./2028. (padome 24.11.2026,
prot. Nr. 5; копия — docs/source-documents/psmk/uznemsanas-noteikumi-2027-28.pdf):
подача 6–22.07.2027 (п. 3.1), конкурс 23.07.2027 (п. 4.15).

JVLMA (добавлено 2026-12-04): правила 2027./2028. (Senāts 04.11.2026, prot. Nr. 8) —
регистрация 31.05–22.06.2027, одна на оба направления и все уровни.

LU (добавлено 2026-12-03): правила 2027./2028. (rīkojums Nr. 1-4/411, 30.11.2026),
п. 1.1.4 — летний приём 07.07–19.07.2027; ранний 01.03–10.03.2027 — с пометкой (см. LU_ROUNDS).

Запуск:
  python src/seed_deadlines.py             # записать черновики
  python src/seed_deadlines.py --selftest  # самотест без базы
"""

from __future__ import annotations

import sys
from datetime import date

from dotenv import load_dotenv

from db import get_service_client

TURIBA_SOURCE_URL = "https://www.turiba.lv/en/admission/admission"

# opens_on/closes_on — год условный (текущий отсчётный), поле label и
# note объясняют, что окно повторяется ежегодно на эти же даты.
TURIBA_EN_ROUNDS = [
    {
        "language_of_instruction": "en",
        "label": "Autumn intake",
        "opens_on": date(2026, 2, 1),
        "closes_on": date(2026, 8, 1),
        "note": "Studies begin at the end of September. Window repeats yearly (Feb 1 – Aug 1), not tied to a specific academic year.",
    },
    {
        "language_of_instruction": "en",
        "label": "Winter intake",
        "opens_on": date(2026, 8, 2),
        "closes_on": date(2026, 12, 1),
        "note": "Studies begin in February. Window repeats yearly (Aug 2 – Dec 1), not tied to a specific academic year.",
    },
]


JK_SOURCE_URL = "https://jk.lv/uznemsana/uznemsana/uznemsanas-noteikumi/"

# Окна относятся ко всем программам JK — degree_level и язык не заданы.
JK_ROUNDS = [
    {
        "label": "Ziemas uzņemšana 2027",
        "opens_on": date(2027, 1, 5),
        "closes_on": date(2027, 2, 5),
        "note": "JK 2027./2028. studiju gada uzņemšanas noteikumi: dokumentus pieņem no 2027. gada 5. janvāra līdz 5. februārim.",
    },
    {
        "label": "Vasaras uzņemšana 2027",
        "opens_on": date(2027, 7, 1),
        "closes_on": None,
        "note": "JK 2027./2028. studiju gada uzņemšanas noteikumi: dokumentus pieņem no 2027. gada 1. jūlija; beigu datums nav norādīts.",
    },
]

R1MK_SOURCE_URL = "https://www.rmk1.lv/lv/studiju-iespejas/ieraksts/pirma-limena-profesionalas-augstakas-izglitibas-uznemsanas-noteikumi/"

# Туры относятся к обеим программам R1MK — degree_level и язык не заданы.
R1MK_ROUNDS = [
    {
        "label": "1. kārta 2027",
        "opens_on": date(2027, 6, 28),
        "closes_on": date(2027, 7, 16),
        "note": (
            "LU R1MK uzņemšanas noteikumi 2027./2028.: pirmā kārta – pieteikšanās uz valsts budžeta finansētajām un "
            "maksas studiju vietām no 2027. gada 28. jūnija līdz 16. jūlijam. Dokumentus elektroniski pieņem no "
            "28. jūnija, klātienē – no 5. jūlija."
        ),
    },
    {
        "label": "2. kārta 2027",
        "opens_on": date(2027, 7, 17),
        "closes_on": date(2027, 7, 30),
        "note": "LU R1MK uzņemšanas noteikumi 2027./2028.: otrā kārta – uz pirmajā kārtā neaizpildītajām vietām, no 2027. gada 17. jūlija līdz 30. jūlijam.",
    },
    {
        "label": "3. kārta 2027",
        "opens_on": date(2027, 8, 2),
        "closes_on": date(2027, 8, 20),
        "note": "LU R1MK uzņemšanas noteikumi 2027./2028.: trešā kārta – uz otrajā kārtā neaizpildītajām vietām, no 2027. gada 2. augusta līdz 20. augustam.",
    },
]

PSMK_SOURCE_URL = "https://psk.lu.lv/_files/ugd/4cfd02_38d7dc7495274cc7a5906b8479e8133e.pdf"

# LU P. Stradiņa medicīnas koledžas uzņemšanas noteikumi 2027./2028. (padomes
# sēde 24.11.2026, prot. Nr. 5; копия — docs/source-documents/psmk/
# uznemsanas-noteikumi-2027-28.pdf), п. 3.1 и 4.15. Одно окно на все программы.
PSMK_ROUNDS = [
    {
        "label": "Pieteikšanās 2027",
        "opens_on": date(2027, 7, 6),
        "closes_on": date(2027, 7, 22),
        "note": (
            "LU P. Stradiņa medicīnas koledžas uzņemšanas noteikumi 2027./2028.: pieteikšanās studijām no 2027. gada "
            "6. jūlija līdz 22. jūlijam (3.1. p.); konkurss – 2027. gada 23. jūlijā (4.15. p.)."
        ),
    },
]

# LU: Uzņemšanas prasības un kritēriji pamatstudiju programmās 2027./2028.
# akadēmiskajā gadā (rīkojums Nr. 1-4/411, 30.11.2026; копия — docs/source-documents/
# lu/uzn-prasibas-pamat-2027-28.pdf), п. 1.1.4. Летний приём — для бакалавриата и
# колледжа (degree_level сравнивается точно, поэтому две записи). Ранний приём
# (01.03–10.03.2027) есть только у семи программ бакалавриата с «formula agrajā
# uzņemšanā». Решения владельца 2026-12-03: «Показать с пометкой», затем «Да, сделай» —
# срок только на карточках этих программ (programme_slugs, миграция 20261203120000).
# Перечень сверяется с документом в самотесте (formulas_lu: has_early_admission).
LU_EARLY_SLUGS = [
    "industrial-engineering-and-management-lv",
    "geoinformatics",
    "business-process-management-lv",
    "business-process-management-en",
    "finance-lv",
    "international-finance-en",
    "occupational-health-and-safety-at-work",
]
LU_SOURCE_URL = (
    "https://www.lu.lv/fileadmin/user_upload/LU.LV/www.lu.lv/"
    "Gribu_studet/Uznemsanas_dokumenti/uzn_pras_pamata_27_28.pdf"
)
_LU_SUMMER_NOTE = (
    "LU uzņemšanas prasības un kritēriji pamatstudiju programmās 2027./2028. akadēmiskajā gadā: vasaras "
    "uzņemšanā pieteikšanās no 07.07.2027. līdz 19.07.2027. (1.1.4. p.)."
)
LU_ROUNDS = [
    {
        "label": "Agrā uzņemšana 2027",
        "degree_level": "bachelor",
        "programme_slugs": LU_EARLY_SLUGS,
        "opens_on": date(2027, 3, 1),
        "closes_on": date(2027, 3, 10),
        "note": (
            "LU uzņemšanas prasības un kritēriji pamatstudiju programmās 2027./2028. akadēmiskajā gadā: agrajā "
            "uzņemšanā pieteikšanās no 01.03.2027. līdz 10.03.2027. (1.1.4. p.). Agrā uzņemšana notiek tikai "
            "programmās, kurām noteikta formula agrajā uzņemšanā (LU iestājpārbaudījums): Industriālā inženierija "
            "un vadība, Ģeoinformātika, Biznesa procesu vadība (latviešu un angļu valodā), Finanses, Starptautiskās "
            "finanses, Arodveselība un drošība darbā. Pārējās programmās – tikai vasaras uzņemšana."
        ),
    },
    {
        "label": "Vasaras uzņemšana 2027",
        "degree_level": "bachelor",
        "opens_on": date(2027, 7, 7),
        "closes_on": date(2027, 7, 19),
        "note": _LU_SUMMER_NOTE,
    },
    {
        "label": "Vasaras uzņemšana 2027 (koledža)",
        "degree_level": "college",
        "opens_on": date(2027, 7, 7),
        "closes_on": date(2027, 7, 19),
        "note": _LU_SUMMER_NOTE,
    },
]

# JVLMA: Uzņemšanas noteikumi 2027./2028. — два документа (направления «Mākslas» и
# «Izglītība un pedagoģija»), оба Senāts 04.11.2026, prot. Nr. 8; копии —
# docs/source-documents/jvlma/uznemsanas-noteikumi-{makslas,izglitiba}-2027-28.docx.
# Регистрация в обоих одна и та же, на всех уровнях — одна запись без уровня.
JVLMA_SOURCE_URL = (
    "https://www.jvlma.lv/data/doc_uznemsanas_process/muzikas-un-makslas-uznemsanas-noteikumi-28052026-8.docx"
)
JVLMA_ROUNDS = [
    {
        "label": "Reģistrācija 2027",
        "opens_on": date(2027, 5, 31),
        "closes_on": date(2027, 6, 22),
        "note": (
            "JVLMA uzņemšanas noteikumi 2027./2028. akadēmiskajam gadam (studiju virzieni «Mākslas» un «Izglītība un "
            "pedagoģija»): reflektantu reģistrācija elektroniski no 2027. gada 31. maija līdz 22. jūnijam, klātienē "
            "2027. gada 19., 21. un 22. jūnijā. Iestājpārbaudījumi (Izglītība un pedagoģija) – no 29. jūnija līdz "
            "3. jūlijam."
        ),
    },
]

# VPK: Uzņemšanas noteikumi Valsts policijas koledžā 2027./2028. studiju (mācību) gadam —
# iekšējie noteikumi 19.11.2026 Nr. 1.4-19 (dome 19.11.2026, prot. Nr. 3); копия —
# docs/source-documents/vpk/uznemsanas-noteikumi-2027-28.pdf. П. 43: регистрация с 17.05.2027,
# конкурс до 31.07.2027. В документе согласование с Valsts policija ещё с «XX. XXXXXXXX».
VPK_SOURCE_URL = "https://www.policijas.koledza.gov.lv/lv/media/6830/download?attachment"
VPK_ROUNDS = [
    {
        "label": "Reģistrācija 2027",
        "opens_on": date(2027, 5, 17),
        "closes_on": date(2027, 7, 31),
        "note": (
            "Uzņemšanas noteikumi Valsts policijas koledžā 2027./2028. studiju (mācību) gadam, 43. punkts: "
            "reflektantu reģistrāciju un pieteikumu pieņemšanu Koledža uzsāk 2027. gada 17. maijā, konkursa "
            "noslēguma termiņš – 2027. gada 31. jūlijs."
        ),
    },
]

# RBK (добавлено 2026-12-12): страница приёма, «Ziemas uzņemšana … BŪVNIECĪBA … 2026./2027. studiju
# gadā»; копия — docs/source-documents/rbk/uznemsana-ziema-2026-27.html. Набор только на одну программу,
# вечерняя форма. Год учебный ещё прежний, а начало учёбы — 1 февраля 2027.
RBK_SOURCE_URL = "https://www.rck.lv/augstaka-izglitiba/uznemsana/"
RBK_ROUNDS = [
    {
        "label": "Ziemas uzņemšana 2027 (vakara studijas)",
        "degree_level": "college",
        "programme_slugs": ["527"],
        "opens_on": date(2026, 12, 15),
        "closes_on": date(2027, 1, 15),
        "note": (
            "RBK ziemas uzņemšana programmā «Būvniecība» 2026./2027. studiju gadā, pilna laika vakara studijas: "
            "dokumentus elektroniski pieņem no 2026. gada 15. decembra līdz 2027. gada 15. janvārim, rezultāti – "
            "20. janvārī, līgumu slēgšana – 27. un 28. janvārī, studiju sākums – 2027. gada 1. februārī."
        ),
    },
]

# Зимний приём 2027 (добавлено 2026-12-13): сроки со страниц самих вузов, копии — в
# docs/source-documents/<вуз>/. Список программ — только тот, что назвал вуз: NIID
# у RTU и RISEBA называет больше программ, чем их собственные страницы.
# Разбор и то, что осталось без записи, — docs/checks/WINTER-ADMISSION-2027-REVIEW.md.
RTU_SOURCE_URL = "https://www.rtu.lv/lv/studijas/uznemsana/ziemas-uznemsana"
_RTU_WINTER_NOTE = (
    "RTU 2027. gada ziemas uzņemšana norisināsies no 5. janvāra plkst. 9.00 līdz 25. janvāra plkst. 16.00; "
    "rezultātus izziņos līdz 2027. gada 29. janvārim."
)
RTU_ROUNDS = [
    {
        "label": "Ziemas uzņemšana 2027",
        "degree_level": "master",
        "programme_slugs": ["aga-01t00", "dmb-33000", "tmk-33000", "wmm-32000"],
        "opens_on": date(2027, 1, 5),
        "closes_on": date(2027, 1, 25),
        "note": _RTU_WINTER_NOTE,
    },
    {
        "label": "Ziemas uzņemšana 2027 (nepilna laika neklātiene, pēc īsā cikla programmas pabeigšanas)",
        "degree_level": "bachelor",
        "programme_slugs": ["icn-31000", "icu-22000-riga"],
        "opens_on": date(2027, 1, 5),
        "closes_on": date(2027, 1, 25),
        "note": _RTU_WINTER_NOTE,
    },
]

# RAI: дата открытия на сайте не названа — в базе пусто.
RAI_SOURCE_URL = "https://rai.lv/news/uznemsana/"
RAI_ROUNDS = [
    {
        "label": "Ziemas uzņemšana 2027",
        "opens_on": None,
        "closes_on": date(2027, 1, 23),
        "note": "RAI: dokumentu iesniegšana ziemas uzņemšanai līdz 2027. gada 23. janvārim, pilna un nepilna laika studijām.",
    },
]

# RISEBA: для тех, кому нужна виза или ВНЖ, срок прошёл 22.11.2026 — это в названии,
# потому что note на сайте не показывается. Докторантура сюда не входит: туда
# принимают весь учебный год.
RISEBA_SOURCE_URL = "https://riseba.lv/nac-studet/ziemas-uznemsana-2026-2027/"
RISEBA_ROUNDS = [
    {
        "label": "Ziemas uzņemšana 2027 (ja nav vajadzīga vīza vai uzturēšanās atļauja / if no visa or residence permit is needed)",
        "programme_slugs": [
            "business-psychology-distance-lv",
            "business-psychology-distance-en",
            "business-management-3-distance-lv",
            "business-management-3-distance-en",
            "niid-4288",
            "niid-707",
            "niid-1873",
            "niid-24263",
        ],
        "opens_on": None,
        "closes_on": date(2027, 1, 17),
        "note": (
            "RISEBA ziemas uzņemšana 2026./2027.: pieteikumu iesniegšana līdz 2027. gada 17. janvārim plkst. 23.59; "
            "reflektantiem, kuriem nepieciešama vīza vai uzturēšanās atļauja, – līdz 2026. gada 22. novembrim."
        ),
    },
]

HOTEL_SCHOOL_SOURCE_URL = "https://hotelschool.lv/wp-content/uploads/2025/11/Uznemsanas_noteikumi_VPO_2026_2027.pdf"
HOTEL_SCHOOL_ROUNDS = [
    {
        "label": "Ziemas uzņemšana 2027",
        "opens_on": date(2026, 10, 5),
        "closes_on": date(2027, 1, 26),
        "note": (
            "HOTEL SCHOOL uzņemšanas noteikumi 2026./2027. studiju gadam, 7.2. un 18.2. punkts: ziemas uzņemšanas "
            "periods no 2026. gada 5. oktobra līdz 2027. gada 26. janvārim."
        ),
    },
]

GFK_SOURCE_URL = "https://www.koledza.lv/index.php/lv/uznemsana"
GFK_ROUNDS = [
    {
        "label": "Ziemas uzņemšana 2027",
        "opens_on": date(2026, 12, 7),
        "closes_on": date(2027, 1, 30),
        "note": "GFK: uzņemšana no 7. decembra līdz 30. janvārim, nodarbību sākums 6. februārī (2026./2027. studiju gads).",
    },
]

# RSU (добавлено 2026-12-15): зимний приём только у «Māszinības» в Риге — страница
# программы в Лиепае (Kurzemes studiju centrs) и её запись в NIID его не называют.
# Начало «14.12.» без года стоит перед «15.01.2027» — это 2026 год. Копия —
# docs/source-documents/rsu/ziemas-uznemsana-2027.txt.
RSU_SOURCE_URL = "https://www.rsu.lv/uznemsana-pamatstudiju-programmas"
RSU_ROUNDS = [
    {
        "label": "Ziemas uzņemšana 2027",
        "programme_slugs": ["nursing-lv"],
        "opens_on": date(2026, 12, 14),
        "closes_on": date(2027, 1, 15),
        "note": (
            "RSU: 2027. gada ziemas uzņemšana programmā «Māszinības» — elektroniskā pieteikšanās 14.12.–15.01.2027. "
            "plkst. 23.59; rezultāti 20.01.2027., līgumi 22.01.2027., semestra sākums 01.02.2027."
        ),
    },
]

# BSA (добавлено 2026-12-16): правила 2027./2028. (Senāts 08.12.2026, prot. Nr. 177; копия —
# docs/source-documents/bsa/uznemsanas-noteikumi-2027-28.pdf), п. 41 — конец приёма граждан ЕС.
# Начало регистрации, по п. 19, назначает Кабинет министров — в базе пусто. Заочных программ
# в каталоге нет, поэтому окно п. 41.2 записано только для магистратуры.
BSA_SOURCE_URL = "https://bsa.edu.lv/docs/admission/uznemsanas_noteikumi_BSA_2027_28.pdf"
_BSA_NOTE = (
    "BSA uzņemšanas noteikumi 2027./2028. studiju gadā, 41. punkts: uzņemšanas noslēguma termiņi ES pilsoņiem — "
    "pilna laika studijām rudens semestrī 31.08.2027., nepilna laika un maģistrantūras programmās 30.09.2027."
)
BSA_ROUNDS = [
    {
        "label": "Uzņemšana 2027 (ES pilsoņiem / EU citizens)",
        "degree_level": "bachelor",
        "opens_on": None,
        "closes_on": date(2027, 8, 31),
        "note": _BSA_NOTE,
    },
    {
        "label": "Uzņemšana 2027, maģistrantūra (ES pilsoņiem / EU citizens)",
        "degree_level": "master",
        "opens_on": None,
        "closes_on": date(2027, 9, 30),
        "note": _BSA_NOTE,
    },
]

# Четыре срока со страниц самих учреждений, прочитаны 2026-12-20 (черновики;
# разбор — docs/checks/RULES-2027-28-FIRST-LOOK.md, «Найдено на сайтах»).
RTK_SOURCE_URL = "https://www.rtk.lv/lv/uznemsana-koledza"
RTK_ROUNDS = [
    {
        "label": "Reģistrācija 2027",
        "opens_on": date(2027, 7, 7),
        "closes_on": date(2027, 7, 22),
        "note": "RTK: reģistrācija studijām notiek no 2027. gada 7. jūlija līdz 22. jūlijam (2027./2028. akadēmiskais gads).",
    },
]

SSE_RIGA_SOURCE_URL = "https://www.sseriga.edu/education/bachelor/admission"
SSE_RIGA_ROUNDS = [
    {
        "label": "Uzņemšana 2027",
        "degree_level": "bachelor",
        "opens_on": None,
        "closes_on": date(2027, 4, 6),
        "note": "SSE Riga: online application must be submitted by April 6, 2027; online Admissions Test on April 17, 2027.",
    },
]

# Заочный приём VRSK (30.11.2026–04.01.2027) не записан: в каталоге программа очная.
VRSK_SOURCE_URL = (
    "https://www.vrk.rs.gov.lv/lv/isa-cikla-profesionalas-augstakas-izglitibas-programma-robezapsardze"
)
VRSK_ROUNDS = [
    {
        "label": "Dokumentu pieņemšana 2027 (pilna laika studijas)",
        "opens_on": date(2027, 6, 7),
        "closes_on": date(2027, 8, 24),
        "note": "VRSK: dokumentu pieņemšana pilna laika studijām no 2027. gada 7. jūnija līdz 24. augustam.",
    },
]

# Таблица на странице: на 1 курс зимой — только e-studijas и только эти пять
# программ; у остальных четырёх в столбце «1. kurss» прочерк.
ALBERTA_SOURCE_URL = "https://www.alberta-koledza.lv/?parent=19&lng=lva"
ALBERTA_WINTER_SLUGS = ["3726", "13", "26928", "15980", "4327"]
ALBERTA_ROUNDS = [
    {
        "label": "Ziemas uzņemšana 2027 (1. kurss – tikai e-studijas)",
        "opens_on": date(2026, 11, 2),
        "closes_on": date(2027, 2, 27),
        "note": "Alberta koledža: pieteikties no 02.11.2026.; ziemas uzņemšana norisinās līdz 2027. gada 27. februārim.",
        "programme_slugs": ALBERTA_WINTER_SLUGS,
    },
]

# вуз -> (окна, источник); запуск пишет все
SOURCES = {
    "turiba": (TURIBA_EN_ROUNDS, TURIBA_SOURCE_URL),
    "juridiska-koledza": (JK_ROUNDS, JK_SOURCE_URL),
    "r1mk": (R1MK_ROUNDS, R1MK_SOURCE_URL),
    "psmk": (PSMK_ROUNDS, PSMK_SOURCE_URL),
    "lu": (LU_ROUNDS, LU_SOURCE_URL),
    "jvlma": (JVLMA_ROUNDS, JVLMA_SOURCE_URL),
    "vpk": (VPK_ROUNDS, VPK_SOURCE_URL),
    "rbk": (RBK_ROUNDS, RBK_SOURCE_URL),
    "rtu": (RTU_ROUNDS, RTU_SOURCE_URL),
    "rai": (RAI_ROUNDS, RAI_SOURCE_URL),
    "riseba": (RISEBA_ROUNDS, RISEBA_SOURCE_URL),
    "hotel-school": (HOTEL_SCHOOL_ROUNDS, HOTEL_SCHOOL_SOURCE_URL),
    "gfk": (GFK_ROUNDS, GFK_SOURCE_URL),
    "rsu": (RSU_ROUNDS, RSU_SOURCE_URL),
    "bsa": (BSA_ROUNDS, BSA_SOURCE_URL),
    "rtk": (RTK_ROUNDS, RTK_SOURCE_URL),
    "sse-riga": (SSE_RIGA_ROUNDS, SSE_RIGA_SOURCE_URL),
    "vrsk": (VRSK_ROUNDS, VRSK_SOURCE_URL),
    "alberta": (ALBERTA_ROUNDS, ALBERTA_SOURCE_URL),
}


def seed(client, university_slug: str, rounds: list[dict], source_url: str) -> None:  # type: ignore[no-untyped-def]
    university = (
        client.table("university").select("id").eq("slug", university_slug).single().execute()
    )
    university_id = university.data["id"]

    # Сроки, которые человек уже подтвердил (правило 6 CLAUDE.md). Запись без
    # verified_at пометку не снимает, но даты под ней переписала бы: повторный
    # запуск вернул бы старые opens_on/closes_on под бейджем «проверено»
    # (аудит 2026-10-04, пункт 6). Поэтому подтверждённое не трогаем вовсе —
    # так же, как seed_formulas.py.
    existing = (
        client.table("application_round").select("label, verified_at").eq("university_id", university_id).execute().data
    )
    confirmed = {row["label"] for row in existing if row["verified_at"]}

    for entry in rounds:
        if entry["label"] in confirmed:
            print(f"{university_slug}: {entry['label']} — уже подтверждено, не трогаю")
            continue
        row = {
            "university_id": university_id,
            "degree_level": entry.get("degree_level"),
            "language_of_instruction": entry.get("language_of_instruction"),
            "label": entry["label"],
            "opens_on": entry["opens_on"].isoformat() if entry["opens_on"] else None,
            "closes_on": entry["closes_on"].isoformat() if entry["closes_on"] else None,
            "note": entry.get("note"),
            "source_url": source_url,
        }
        # programme_slugs — срок только для части программ вуза; нет — для всех
        row["programme_slugs"] = entry.get("programme_slugs")
        # upsert, не insert: повторный запуск не должен плодить дубли.
        # verified_at/verified_by в row нет вовсе — их ставит только человек.
        client.table("application_round").upsert(row, on_conflict="university_id,label").execute()
        print(f"{university_slug}: {entry['label']}")


class _FakeTable:
    """Поддельная таблица для самотеста: отдаёт заранее заданные строки и
    запоминает, что в неё пытались записать."""

    def __init__(self, rows: list[dict], written: list[dict]) -> None:
        self._rows = rows
        self._written = written
        self._single = False

    def select(self, *_columns):  # type: ignore[no-untyped-def]
        return self

    def eq(self, *_filter):  # type: ignore[no-untyped-def]
        return self

    def single(self):  # type: ignore[no-untyped-def]
        self._single = True
        return self

    def upsert(self, row, on_conflict=None):  # type: ignore[no-untyped-def]
        self._written.append(row)
        return self

    def execute(self):  # type: ignore[no-untyped-def]
        data = self._rows[0] if self._single else self._rows
        return type("Result", (), {"data": data})()


class _FakeClient:
    def __init__(self, tables: dict[str, list[dict]]) -> None:
        self._tables = tables
        self.written: dict[str, list[dict]] = {}

    def table(self, name: str) -> _FakeTable:
        return _FakeTable(self._tables.get(name, []), self.written.setdefault(name, []))


def selftest() -> None:
    client = _FakeClient(
        {
            "university": [{"id": "uni-1"}],
            "application_round": [
                {"label": "Autumn intake", "verified_at": "2026-12-14T10:00:00+00:00"},
                {"label": "Winter intake", "verified_at": None},
            ],
        }
    )
    seed(client, "turiba", TURIBA_EN_ROUNDS, TURIBA_SOURCE_URL)
    written = client.written["application_round"]
    assert [row["label"] for row in written] == ["Winter intake"], written
    assert "verified_at" not in written[0] and "verified_by" not in written[0], written[0]

    # в пустой базе пишутся оба срока
    empty = _FakeClient({"university": [{"id": "uni-1"}]})
    seed(empty, "turiba", TURIBA_EN_ROUNDS, TURIBA_SOURCE_URL)
    assert len(empty.written["application_round"]) == 2

    # летний приём JK без даты окончания — в базе пусто, а не ошибка
    jk = _FakeClient({"university": [{"id": "uni-2"}]})
    seed(jk, "juridiska-koledza", JK_ROUNDS, JK_SOURCE_URL)
    summer = jk.written["application_round"][1]
    assert summer["opens_on"] == "2027-07-01" and summer["closes_on"] is None, summer
    assert summer["degree_level"] is None and summer["language_of_instruction"] is None, summer

    # туры R1MK идут подряд, без наложения
    for earlier, later in zip(R1MK_ROUNDS, R1MK_ROUNDS[1:]):
        assert earlier["closes_on"] < later["opens_on"], (earlier["label"], later["label"])
    # окно PSMK не перевёрнуто
    assert all(r["opens_on"] < r["closes_on"] for r in PSMK_ROUNDS)
    assert all(r["opens_on"] < r["closes_on"] for r in JVLMA_ROUNDS)
    assert all(r["opens_on"] < r["closes_on"] for r in VPK_ROUNDS)
    # RBK: зимний набор только на Būvniecība
    assert [r["programme_slugs"] for r in RBK_ROUNDS] == [["527"]]
    # зимний приём: закрывается в январе 2027; у RTU метки разные (upsert по label)
    for winter in (RTU_ROUNDS, RAI_ROUNDS, RISEBA_ROUNDS, HOTEL_SCHOOL_ROUNDS, GFK_ROUNDS):
        assert all((r["closes_on"].year, r["closes_on"].month) == (2027, 1) for r in winter)
        assert len({r["label"] for r in winter}) == len(winter)
    assert all(r["opens_on"] < r["closes_on"] for r in RTK_ROUNDS + VRSK_ROUNDS + ALBERTA_ROUNDS)
    # LU: по записи на уровень, метки разные (upsert по university_id,label)
    assert {r["degree_level"] for r in LU_ROUNDS} == {"bachelor", "college"}
    # ранний приём — только бакалавриат, и пометка об этом в названии
    early = [r for r in LU_ROUNDS if r["label"].startswith("Agrā")]
    assert len(early) == 1 and early[0]["degree_level"] == "bachelor" and early[0]["programme_slugs"] == LU_EARLY_SLUGS
    # перечень — ровно программы с формулой раннего приёма в документе 2027/28
    import formulas_lu

    parsed = formulas_lu.parse_document(formulas_lu.load_text(formulas_lu.REPO_ROOT / formulas_lu.EDITIONS[2027].copy_path))
    assert sorted(s for p in parsed if p.has_early_admission for s in p.slugs) == sorted(LU_EARLY_SLUGS)
    assert len({r["label"] for r in LU_ROUNDS}) == len(LU_ROUNDS)
    print("самотест пройден")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    if "--selftest" in sys.argv:
        selftest()
    else:
        load_dotenv()
        client = get_service_client()
        # python src/seed_deadlines.py rsu — только перечисленные вузы
        only = {arg for arg in sys.argv[1:] if not arg.startswith("--")}
        for slug, (rounds, source_url) in SOURCES.items():
            if not only or slug in only:
                seed(client, slug, rounds, source_url)
