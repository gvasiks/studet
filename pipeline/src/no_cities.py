"""Города норвежских программ: где их нет в данных DBH.

Прочитано на сайтах вузов 2026-12-20 (у четырёх вузов адрес взят из
государственного реестра организаций data.brreg.no). Как собиралось и что
осталось без города — docs/PLAN-NORWAY.md, «Ход работ».

HOME_CITY — вузы, у которых очные программы общей подачи идут в одном городе.
CAMPUSES — вузы с несколькими городами: предложение -> город, как на странице
вуза. Ключ — название предложения из таблицы 370 слово в слово. Переименуют
предложение — оно останется без города, а сборщик назовёт лишнюю строку
таблицы: угадывать по похожему названию не будем.

Нет здесь Nord universitet и VID: их robots.txt закрывает сайт для ClaudeBot.
"""

from __future__ import annotations

VERIFIED_AT = "2026-12-20"
REGISTER = "https://data.brreg.no/enhetsregisteret/api/enheter/"

HOME_CITY: dict[str, tuple[str, str]] = {
    "0217": ("kautokeino", "https://samas.no/"),
    "0232": ("molde", "https://www.himolde.no/om/kontakt/"),
    "0236": ("volda", REGISTER + "974809672"),
    "1110": ("oslo", "https://www.uio.no/om/finn-fram/omrader/"),
    "1120": ("bergen", REGISTER + "874789542"),
    "1160": ("stavanger", REGISTER + "971564679"),
    "1173": ("as", "https://www.nmbu.no/om/kontakt-oss"),  # Ås
    "1220": ("oslo", REGISTER + "971526378"),
    "1240": ("bergen", "https://www.nhh.no/"),
    "1260": ("oslo", "https://www.nih.no/"),
    "8202": ("oslo", "https://ldh.no/"),
    "8221": ("oslo", "https://mf.no/"),
    "8224": ("trondheim", REGISTER + "971574747"),
    "8232": ("kristiansand", "https://ansgarhoyskole.no/om-ansgar/kontakt"),
    "8234": ("oslo", "https://fih.fjellhaug.no/"),
}

# Предложения этих вузов, которые идут не в их городе или неизвестно где.
NOT_AT_HOME = {("1160", "Sykepleie, distriktsvennlig i Ryfylke")}

CAMPUSES: dict[str, tuple[str, dict[tuple[str, ...], list[str]]]] = {
    "0238": ("https://www.hvl.no/studier/studieprogram/studietilbod/", {
        ("bergen",): [
            "Ingeniør, marinteknikk", "Ingeniør, bærekraftig produksjon og sirkulærøkonom", "Ingeniør, energiteknologi",
            "Ingeniør, havteknologi", "Ingeniør, kjemi", "Ingeniør, bygg", "Ingeniør, data",
            "Landmåling og eiendomsdesign", "Folkehelsearbeid", "Lærer, 1.-13. trinn, kroppsøving og idrettsfag",
            "Tegnspråk og tolking", "Ergoterapi", "Radiografi", "Fysioterapi",
            # У Sogndal и Stord свои предложения с городом в названии; оставшиеся, по предметам, — Берген.
            "Grunnskolelærer, 1.-7. trinn, kroppsøving", "Grunnskolelærer, 1.-7. trinn, musikk",
            "Grunnskolelærer, 1.-7. trinn, samfunnsfag", "Grunnskolelærer, 1.-7. trinn, engelsk",
            "Grunnskolelærer, 1.-7. trinn, naturfag", "Grunnskolelærer, 1.-7. trinn, KRLE",
            "Grunnskolelærer, 1.-7. trinn, kunst og håndverk", "Grunnskolelærer, 1.-7. trinn, mat og helse",
            "Grunnskolelærer, 5.-10. trinn, kunst og håndverk", "Grunnskolelærer, 5.-10. trinn, engelsk",
            "Grunnskolelærer, 5.-10. trinn, KRLE", "Grunnskolelærer, 5.-10. trinn, matematikk",
            "Grunnskolelærer, 5.-10. trinn, samfunnsfag", "Grunnskolelærer, 5.-10. trinn, norsk",
            "Grunnskolelærer, 5.-10. trinn, mat og helse", "Grunnskolelærer, 5.-10. trinn, musikk",
        ],
        ("bergen", "forde", "haugesund"): ["Bioingeniør"],
        ("forde",): ["Ingeniør, elektroteknologi, deltid"],
        ("haugesund",): ["Nautikk med integrert praksis", "Ingeniør, brannsikkerhet"],
        ("sogndal",): [
            "Idrett, trening, helse", "Landskapsplanlegging med landskapsarkitektur", "Geologi og geofare",
            "Reiseliv, markedsføring og ledelse, bachelor", "Eiendomsmegling, økonomi og jus", "Vernepleie, deltid",
            "Barnevern",
        ],
        ("stord",): ["Kunstfag - Musikk og visuell kunst"],
    }),
    "0256": ("https://www.hiof.no/studier/programmer/", {
        ("fredrikstad",): [
            "Ingeniør, maskin: industriell produktutvikling", "Ingeniør, bygg og miljø",
            "Ingeniør, elektro: elektronikk og grønn energi", "Innovasjon og prosjektledelse", "Bioingeniør",
            "Vernepleie", "Barnevern", "Sosialt arbeid", "Arbeids- og velferdsfag",
        ],
        ("halden",): [
            "Barnehagelærer", "Barnehagelærer, deltid", "Grunnskolelærer, 1.-7. trinn", "Grunnskolelærer, 5.-10. trinn",
            "Informatikk: design og utvikling av IT-systemer", "Ingeniør, data", "Informasjonssystemer",
            "Kommunikasjon, bachelor", "Digitale medier og design", "Økonomi og administrasjon",
            "Økonomi og administrasjon, deltid", "Regnskap",
        ],
    }),
    "1130": ("https://uit.no/utdanning", {
        ("alta",): ["Menneskelig yteevne i Arktis, bachelor", "Arktisk friluftsliv og naturguiding"],
        ("alta", "narvik"): ["Ingeniør, elkraftteknikk"],
        ("harstad",): ["Internasjonal beredskap"],
        ("kirkenes",): ["Sikkerhet og beredskap"],
        ("tromso",): [
            "Ingeniør, automasjon", "Ingeniør, droneteknologi", "Ingeniør, bærekraftig teknologi", "Ingeniør, havteknologi",
            "Nautikk", "Samfunnssikkerhet", "Trening, prestasjon og helse", "Bioteknologi", "Fiskeri- og havbruksvitenskap",
            "Akvamedisin", "Biologi", "Pedagogikk, bachelor", "Spesialpedagogikk", "Biomedisin", "Bioingeniørfag",
            "Samfunnsplanlegging", "Sosialantropologi", "Sosiologi", "Statsvitenskap", "Kunsthistorie, bachelor",
            "Nordsamisk på morsmålsnivå, bachelor", "Medie- og dokumentasjonsvitenskap", "Russisk og russlandsstudier",
            "Engelsk, bachelor", "Nordisk språk og litteratur", "Spansk- og latinamerikanske studier", "Arkeologi",
            "Historie, bachelor", "Filosofi, bachelor", "Paramedisin", "Ergoterapi", "Radiografi", "Fysioterapi",
            "Ernæring", "Rettsvitenskap", "Medisin", "Odontologi", "Tannpleie", "Farmasi",
            "Bærekraftig kjemi og innovasjon", "Informatikk, datamaskinsystemer", "Kunstig intelligens", "Fornybar energi",
            "Romfysikk", "Anvendt fysikk og matematikk", "Lektor, 8.-13. trinn, realfag", "Fysikk og matematikk",
            "Lektor, 8.-13. trinn, språk og samfunnsfag", "Ledelse, innovasjon og marked",
            "Samfunnsøkonomi med datavitenskap", "Psykologi, bachelor", "Psykologi, profesjonsstudium",
        ],
    }),
    "1150": ("https://www.ntnu.no/studier/alle", {
        ("gjovik",): [
            "Grafisk design", "Interaksjonsdesign", "Logistikkledelse", "Økonomi og ledelse, deltid, bachelor",
            "Økonomi og ledelse, bachelor", "Ingeniør,  byggkonstruksjoner (fleksibel), deltid",
            "Ingeniør, byggkonstruksjoner", "Ingeniør, produksjon og produktutvikling,fleksibel, deltid",
            "Ingeniør, produksjon og produktutvikling", "Ingeniør, elektro", "Paramedisin", "Sykepleie, fleksibelt",
            "Produktdesign og teknologi, bachelor",
        ],
        ("alesund",): [
            "Biomarin innovasjon", "Biovitenskap og laboratorieteknologi", "Ingeniør, mekatronikk og produktdesign",
            "Nautikk", "Shipping management", "Ingeniør, skipsingeniør", "Markedsføring, innovasjon og ledelse",
            "Økonomi, administrasjon og internasjonal business",
        ],
        ("trondheim",): [
            "Yrkesfaglærer, bygg- og anleggsteknikk", "Yrkesfaglærer, helse- og oppvekstfag",
            "Yrkesfaglærer, restaurant- og matfag", "Yrkesfaglærer, elektro og datateknologi",
            "Yrkesfaglærer, teknologi og industrifag", "Grunnskolelærer, 5.-10. trinn, med matematikk",
            "Grunnskolelærer, 5.-10. trinn, med norsk", "Grunnskolelærer, 1.-7. trinn",
            "Arkiv, museum og dokumentasjonsforvaltning", "Industriell design", "Ingeniør, logistikk",
            "Industriell økonomi og teknologiledelse", "Kunsthistorie, bachelor", "Drama og teater, bachelor",
            "Filmproduksjon", "Filmvitenskap, bachelor", "Medievitenskap, bachelor", "Ingeniør, havbruk", "Biologi",
            "Matvitenskap, teknologi og bærekraft", "Ingeniør, kjemi og materialteknologi", "Fysikk og matematikk",
            "Industriell kjemi, materialer og bioteknologi", "Bioteknologi", "Fysikk", "Kjemi", "Nanoteknologi",
            "Ingeniør, elektronisk systemingeniør", "Elektronisk systemdesign og innovasjon",
            "Tradisjonelt bygghandverk, deltid", "Ingeniør, maskin", "Ingeniør, flyingeniør", "Bygg og infrastruktur",
            "Maskin- og energiteknologi", "Marin teknikk", "Georessurser og geoteknologi", "Ingeniørgeologi", "Geologi",
            "Ingeniørvitenskap og IKT", "Økonomi og administrasjon, siviløkonom", "Økonomi og administrasjon",
            "Informatikk", "Digital forretningsutvikling", "Datateknologi", "Energi og miljø",
            "Lektor i realfag, 8.-13. trinn", "Musikkvitenskap, bachelor", "Musikkteknologi", "Geografi, bachelor",
            "Sosialantropologi, bachelor", "Lektor i geografi, 8.-13. trinn", "Bevegelsesvitenskap, bachelor", "Ergoterapi",
            "Fysioterapi", "Audiologi", "Allmenn litteraturvitenskap, bachelor", "Norsk tegnspråk, bachelor",
            "Lektor i språkfag/engelsk, 8.-13. trinn", "Lektor i språkfag/fransk, 8.-13. trinn",
            "Lektor i språkfag/nordisk, 8.-13. trinn", "Lektor i språkfag/tysk, 8.-13. trinn", "Engelsk, bachelor",
            "Fransk, bachelor", "Nordisk språk og litteratur, bachelor", "Tysk, bachelor", "Spansk, bachelor",
            "Antikkens kultur og klassiske fag", "Europastudier med statsvitenskap", "Arkeologi", "Historie, bachelor",
            "Lektor i historie, 8.-13. trinn", "Europastudier med språk", "Kulturminneforvaltning og museum",
            "Filosofi og etikk - filosofi", "Filosofi og etikk - etikk", "Religionsvitenskap, bachelor",
            "Samfunns- og idrettsvitenskap", "Lektor i kroppsøving og idrettsfag, 8.-13. trinn", "Sosiologi, bachelor",
            "Statsvitenskap, bachelor", "Lektor i samfunnsfag, 8.-13. trinn", "Vernepleie", "Barnevern", "Sosialt arbeid",
            "Arkitektur", "Cybersikkerhet og datakommunikasjon", "Kybernetikk og robotikk", "Samfunnsøkonomi, master",
            "Samfunnsøkonomi, bachelor", "Pedagogikk, bachelor", "Matematiske fag, bachelor", "Psykologi, bachelor",
            "Psykologi, profesjonsstudium", "Ingeniør, elektrifisering og digitalisering",
        ],
    }),
    "1171": ("https://www.uia.no/studier/program/", {
        ("grimstad",): [
            "Ingeniør, mekatronikk", "Ingeniør, byggdesign", "Ingeniør, fornybar energi",
            "Industriell økonomi og teknologiledelse", "Multimedieteknologi og -design", "Ingeniør, data",
            "Akademisk e-sport", "Ingeniør, elektronikk", "Kunstig intelligens", "Vernepleie",
        ],
        ("grimstad", "kristiansand"): ["Barnehagelærer"],
        ("kristiansand",): [
            "Lektor, 8.-13. trinn, m/idrett i første studieår", "Lektor, 8.-13. trinn, m/historie i første studieår",
            "Lektor, 8.-13. trinn, m/engelsk i første studieår", "Lektor, 8.-13. trinn, m/norsk i første studieår",
            "Lektor, 8-13 trinn, m/matematikk i første studieår", "Lektor, 8-13 trinn, m/naturfag i første studieår",
            "Lektor, 8.-13. trinn, m/religion i første studieår", "Lektor, 8-13 trinn,m/fremmedspr. i første studieår",
            "Lektor, 8-13, m/samf. kunnsk. i første studieår", "Grunnskolelærer, 5.-10. trinn",
            "Grunnskolelærer, 1.-7. trinn", "Visuell kunst og formidling, bachelor", "Teater, skuespill og regi, bachelor",
            "Folkehelsearbeid", "Samfunnsrettet ernæringsarbeid", "IT og informasjonssystemer, bachelor",
            "Biologi, bachelor", "Bioingeniør", "Film, litteratur og teater",
            "Kommunikasjon, kommunikasjon og medier, bachelor", "Kommunikasjon, medieproduksjon, bachelor",
            "Nordisk språk og litteratur, bachelor", "Økonomi og administrasjon - siviløkonom", "Markedsføring og ledelse",
            "Økonomi og administrasjon", "Rettsvitenskap", "Idrett, bachelor", "Samfunnsplanlegging og kommunikasjon",
            "Globale utviklingsstudier, bachelor", "Anvendt filosofi", "Historie, bachelor",
            "Religion, etikk og samfunn, bachelor", "Barnevern", "Sosialt arbeid", "Sosiologi", "Pedagogikk, bachelor",
            "Spesialpedagogikk", "Industriell matematikk", "Statsvitenskap, bachelor", "Engelsk, bachelor", "Psykologi",
        ],
    }),
    "1175": ("https://www.oslomet.no/studier/studieoversikt/", {
        ("lillestrom",): [  # кампус Kjeller
            "Yrkesfaglærer i salg, service og reiseliv", "Yrkesfaglærer i bygg og anleggsteknikk",
            "Yrkesfaglærer i helse- og oppvekstfag", "Yrkesfaglærer i restaurant- og matfag",
            "Yrkesfaglærer i håndverk, design og prod.utvikling", "Yrkesfaglærer i elektro og datateknologi",
            "Yrkesfaglærer i teknologi og industrifag", "Yrkesfaglærer i informasjonstekn. og medieprod.",
            "Yrkesfaglærer i frisør, blomster, interiør, ekspd.", "Produktdesign", "Sykepleie, Kjeller", "Vernepleie",
            "Psykologi med vekt på adferdsanalyse",
        ],
        ("oslo",): [
            "Ingeniør, maskin", "Ingeniør, elektro - elektronikk", "Ingeniør, elektro - automatisering og robotikk",
            "Ingeniør, bioteknologi og kjemi", "Barnehagelærer", "Barnehagelærerutdanning - arbeidsplassbasert, deltid",
            "Administrasjon og ledelse i offentlig virksomhet", "Økonomi og administrasjon - siviløkonom",
            "Økonomi og administrasjon", "Kunst og design - kunst og formidling", "Drama og teaterkommunikasjon, bachelor",
            "Kunst og design - mote og produksjon", "Lærer, 1.-13. trinn, design, kunst og håndverk", "Ingeniør, bygg",
            "Ingeniør, energi og miljø i bygg", "Bibliotek- og informasjonsvitenskap, bachelor", "Arkivvitenskap",
            "Informasjonsteknologi, bachelor", "Ingeniør, data", "Anvendt datateknologi",
            "Ingeniør, matematisk modellering og datavitenskap", "Journalistikk", "Fotojournalistikk",
            "Medier og kommunikasjon, bachelor", "Norsk tegnspråk", "Utviklingsstudier, bachelor", "Paramedisin",
            "Grunnskolelærer, 1.-7. trinn", "Lærer, 1.-13. trinn, kroppsøving og idrettsfag",
            "Grunnskolelærer, 5.-10. trinn, norsk", "Grunnskolelærer, 5.-10. trinn, engelsk",
            "Grunnskolelærer, 5.-10. trinn, matematikk", "Grunnskolelærer, 1.-7. trinn med steinerpedagogikk",
            "Skolefritidspedagogikk, deltid, bachelor", "Barnevern", "Sosialt arbeid", "Ergoterapi", "Fysioterapi",
            "Ortopediingeniør", "Radiografi", "Bioingeniør", "Farmasi",
        ],
    }),
    "1176": ("https://www.usn.no/studier/finn-studier/", {
        ("bo",): [  # Bø
            "Friluftslivveiledning", "Idrettscoaching", "Kulturledelse", "Natur- og miljøforvaltning", "Eiendomsmegling",
            "Entreprenørskap og bærekraftig innovasjon", "Språk og litteratur - spansk",
            "Språk og litteratur - engelsk, deltid", "Språk og litteratur - norsk", "Språk og litteratur - engelsk",
            "Språk og litteratur - spansk, deltid", "Språk og litteratur - norsk, deltid",
        ],
        ("borre",): [  # кампус Vestfold: Raveien 215, 3184 Borre
            "Ingeniør, maskin - produktdesign", "Ingeniør, elektro - elektro-automasjon og robotikk",
            "Ingeniør, data - cybersikkerhet", "Ingeniør, elektronikk-mikroteknologi og datasystem",
            "Barnehagelærer, Vestfold", "Grunnskolelærer, 1.-7. trinn, Vestfold", "Grunnskolelærer, 5.-10. trinn, Vestfold",
            "Trening, ernæring og helse, Vestfold", "Marinteknisk drift", "Nautikk", "Skipsfart og logistikk",
            "Økonomi og ledelse, Vestfold", "Språk og formidling", "Historie, Vestfold, bachelor",
            "Lektor, historie, 8.-13. trinn", "Sosiologi, bachelor", "IT og ledelse", "Sykepleie, Vestfold",
            "Ungdomsarbeid og fritidspedagogikk",
        ],
        ("drammen",): ["Visuell kommunikasjon", "Statsvitenskap", "Radiografi"],
        ("honefoss",): ["Markedsføringsledelse", "Jus", "Forretningsjus og økonomi"],
        ("kongsberg",): [
            "Ingeniør, data - cyber physical systems", "Ingeniør, elektronikk - kybernetikk",
            "Ingeniør, maskin - produktutvikling", "Optometri",
        ],
        ("notodden",): [
            "Kunst og design i samfunn - håndverk og design", "Kunst og design i samfunn - visuell kunst",
            "Kunst og design i samfunn - digital mediedesign", "Lærer, 1.-13. trinn, design, kunst og håndverk",
            "Lærer, 1.-13. trinn, kroppsøving og idrettsfag", "Spesialpedagogikk",
        ],
        ("porsgrunn",): [
            "Ingeniør, bygg - konstruksjon og byggdesign", "Ingeniør, bygg - plan og infrastruktur",
            "Ingeniør, elektro - elkraft og bærekraftig energi", "Ingeniør, kjemi - ren energi- og prosessteknologi",
            "Ingeniør, maskin - konstruksjonsteknikk", "Ingeniør, elektro - informatikk og automatisering",
            "Ingeniør, data - softwareutvikling", "Barnevern",
        ],
        ("rauland",): ["Tradisjonskunst: tre, metall eller tekstilhåndverk, bachelor", "Folkemusikk, bachelor"],
    }),
    "1177": ("https://www.inn.no/studier/vare-studier/", {
        ("blaestad",): ["Landbruksteknikk", "Agronomi"],  # Blæstad, 8 км от Хамара
        ("elverum",): ["Lærer, 1.-13. trinn, kroppsøving og Idrettsfag", "Fysioterapi", "Tannpleie"],
        ("evenstad",): ["Skogfag", "Utmarksforvaltning"],
        ("hamar",): [
            "Barnehagelærer", "Barnehagelærerutdanning - arbeidsplassbasert, deltid", "Barnehagelærer, samlingsbasert",
            "Musikkformidling", "Grunnskolelærer, 1.-7. trinn", "Grunnskolelærer, 1.-7. trinn, samlingsbasert",
            "Lærer, 1.-13. trinn, musikk", "Grunnskolelærer, 5.-10. trinn",
            "Grunnskolelærer, 5.-10. trinn, samlingsbasert", "Lektor, 8.-13. trinn, språkfag",
            "Spillkunst og animasjon", "Kunstig intelligens- utvikling og anvendelse", "Spillteknologi", "Bioingeniør",
        ],
        ("lillehammer",): [
            "Pedagogikk - fleksibelt, deltid", "Pedagogikk, bachelor", "Spesialpedagogikk", "Dokumentar- og TV-produksjon",
            "Prosjekt- og prod.ledelse for dokumentar og TV", "Dokumentar- og TV-regi", "Filosofi, politikk og økonomi",
            "Rettsvitenskap", "Internasjonale studier, bachelor", "Sport Management",
            "Idrettsvitenskap- helse og treningsfysiologi", "Vernepleie", "Barnevern", "Sosialt arbeid",
            "Psykologi, bachelor",
        ],
        ("rena",): [
            "Markedsføring og serviceledelse", "Regnskap og økonomirådgivning", "Beredskap og krisehåndtering",
            "Ledelse, digitalisering og sikkerhet",
        ],
    }),
}

BY_OFFER: dict[tuple[str, str], list[str]] = {
    (number, name): list(cities)
    for number, (_source, places) in CAMPUSES.items()
    for cities, names in places.items()
    for name in names
}


def city_from_table(university_no: str, offer: str, online: bool) -> list[str]:
    """Города предложения; пусто — не знаем. Сетевая программа вуза с одним
    городом города не получает: учатся не в нём."""
    if (university_no, offer) in BY_OFFER:
        return BY_OFFER[(university_no, offer)]
    if university_no in HOME_CITY and not online and (university_no, offer) not in NOT_AT_HOME:
        return [HOME_CITY[university_no][0]]
    return []
