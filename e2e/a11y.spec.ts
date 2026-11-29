import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

// Ключевые маршруты обеих аудиторий — не все (verification/favorites/
// calculator без подтверждённой формулы почти пусты, calculator сам по
// себе клиентский повтор тех же HeroUI-полей, что и в анкете). Ревью
// 2026-09, пункт 15: "клавиатурный проход по новым экранам на обоих
// языках" был сделан руками (см. коммит с фиксами) — это его
// автоматизированное продолжение на каждый push.
// /programmes/gfk/110 — программа из NIID: на ней есть блоки «Ko iegūsi» и
// «Par programmu» (диплом и описание), которых нет у программ ЛУ.
// /programmes/lu/economics/calculator — калькулятор с формулой; /programmes/lu/nav-tadas — страница
// «не найдено» (код ответа 404, но вёрстка своя — её тоже проверяем).
// /programmes?page=2 — навигация по страницам каталога (с 2026-10-16)
// /programmes/lu/biology — прошлогодний конкурс с двумя подпрограммами
// (блок statistika.vupp.lv, с 2026-10-18; у economics он с одной таблицей);
// /programmes/du/niid-94 — 24 подпрограммы, каждая свёрнута в <details>
// /programmes/rtu/computer-science-236 — английская программа: блоки стоимости и документов (после подтверждения)
// /programmes/juridiska-koledza/126-lv — подтверждённые сроки приёма со строкой «проверено … источник» (с 2026-11-22)
const ROUTES = ["", "/programmes", "/programmes?page=2", "/programmes/lu/economics", "/programmes/lu/biology", "/programmes/du/niid-94", "/programmes/rtu/computer-science-236", "/programmes/juridiska-koledza/126-lv", "/programmes/lu/economics/calculator", "/programmes/gfk/110", "/programmes/lu/nav-tadas", "/survey", "/match", "/rights", "/student-permit", "/student-documents", "/glossary", "/privacy", "/favorites"];
const LOCALES = ["lv", "en-lv", "lt-lv"] as const;

for (const locale of LOCALES) {
  for (const route of ROUTES) {
    test(`нет нарушений axe на /${locale}${route}`, async ({ page }) => {
      await page.goto(`/${locale}${route}`);
      const results = await new AxeBuilder({ page }).analyze();
      expect(results.violations, JSON.stringify(results.violations, null, 2)).toEqual([]);
    });
  }
}

// Литва: каталог, карточка, анкета, расчёт балла, «куда я прохожу»,
// словарь, права и политика. /lt/verification — внутренней страницы у
// Литвы нет, проверяется вёрстка страницы «не найдено». Адреса существуют
// только при
// NEXT_PUBLIC_PREVIEW_COUNTRIES=1 (локально — .env.local, в CI — ci.yml).
const LT_ROUTES = [
  "/lt",
  "/lt/programmes",
  "/lt/programmes/vu/medicina",
  // расчёт балла: форма (медицина) и страница «расчёта нет» (предметная педагогика)
  "/lt/programmes/vu/medicina/calculator",
  "/lt/programmes/vu/dalyko-pedagogika/calculator",
  "/lt/favorites",
  "/lt/match",
  "/lt/survey",
  "/lt/programmes?interest=it",
  "/lt/glossary",
  "/lt/rights",
  "/lt/privacy",
  // путь ВНЖ Литвы (2026-11-19)
  "/lt/student-permit",
  "/en-lt/student-permit",
  // документы Литвы (2026-11-20)
  "/lt/student-documents",
  "/en-lt/student-documents",
  "/lt/verification",
  "/en-lt",
  "/en-lt/programmes",
  "/en-lt/programmes/vu/medicina",
  "/en-lt/glossary",
  "/en-lt/rights",
  "/en-lt/privacy",
  // Литва на латышском (решение 2026-10-06). Латвия на литовском (/lt-lv)
  // открыта без флага и проверяется выше вместе с остальными адресами Латвии.
  "/lv-lt",
  "/lv-lt/programmes",
  "/lv-lt/programmes/vu/medicina",
  "/lv-lt/glossary",
  "/lv-lt/rights",
  "/lv-lt/privacy",
  // Фильтр «Страна» в каталоге (2026-10-10). Общий список двух стран — вид по
  // умолчанию, он проверяется адресами «…/programmes» выше; здесь — выбор
  // одной страны: своей и чужой для раздела. Фильтр виден, только когда
  // открыто больше одной страны.
  "/lv/programmes?country=LV",
  "/lt/programmes?country=LT",
  "/en-lv/programmes?country=LT",
  // Эстония (с 2026-10-11): каталог, карточка программы и список сохранённых
  // на трёх нынешних языках; остальных разделов у неё пока нет.
  "/en-ee",
  "/lv-ee",
  "/lt-ee",
  "/lv-ee/programmes?country=EE",
  "/lv-ee/programmes?country=EE&interest=it",
  "/en-ee/programmes?country=EE&level=college",
  "/lv-ee/programmes/ut/informaatika-4",
  "/en-ee/programmes/taltech/informaatika-0",
  "/lt-ee/favorites",
  "/lv-ee/survey",
  // Эстонский язык интерфейса (с 2026-10-12): у Эстонии и у двух других
  // стран. Латвийские и литовские словарь терминов, права и политика
  // переведены на эстонский 2026-10-13; тогда же написаны эстонские.
  "/et",
  "/et/programmes?country=EE",
  "/et/programmes/ut/informaatika-4",
  // сроки приёма: программа с конкурсом (действующим до 18.10.2026, потом он
  // показывается как прошлый приём) и программа с прошлым приёмом
  "/lv-ee/programmes/tlu/lingvistika",
  "/et/programmes/ebs/rahvusvaheline-arijuhtimine-mba-1",
  // условия конкурса со страницы SAIS: три варианта нагрузки с ценами и
  // конкурс с двумя ценами по семестрам
  "/lv-ee/programmes/pallas/maal",
  "/en-ee/programmes/ebs/ettevotlus-ja-arijuhtimine",
  // правило конкурса (с 2026-10-15): пороги TalTech с рейтингом и только
  // порог (балл ТÜ — на /lv-ee/programmes/ut/informaatika-4 выше)
  "/en-ee/programmes/taltech/informaatika-ja-tehisintellekt",
  // английская магистратура: блок «Documents to prepare» (с 2026-11-23)
  "/en-ee/programmes/ut/rahvusvaheline-oigus-ja-inimoigused",
  // условия магистратуры TalTech 2027/28 текстом решения, со строкой для
  // иностранцев и GRE (с 2026-11-27)
  "/en-ee/programmes/taltech/puidu-plasti-ja-tekstiilitehnoloogia",
  // бакалавриат и колледжи TalTech 2027/28 текстом решения: общая ячейка
  // Mereakadeemia и строка про SAT (с 2026-11-28)
  "/en-ee/programmes/taltech/laevamehaanika",
  "/lv-ee/programmes/taltech/kuberturbe-tehnoloogiad-0",
  "/et/programmes/taltech/riistvara-arendus-ja-programmeerimine",
  "/et/survey",
  "/et-lv",
  "/et-lv/programmes",
  "/et-lv/match",
  "/et-lv/programmes/lu/economics/calculator",
  "/et-lv/glossary",
  "/et-lv/rights",
  "/et-lv/student-permit",
  "/et-lv/student-documents",
  "/et-lv/privacy",
  "/et-lt",
  "/et-lt/match",
  "/et-lt/glossary",
  "/et-lt/rights",
  "/et-lt/privacy",
  "/et/glossary",
  "/et/rights",
  "/et/privacy",
  // путь ВНЖ Эстонии (2026-11-19)
  "/et/student-permit",
  "/en-ee/student-permit",
  "/et/student-documents",
  "/en-ee/student-documents",
  "/lv-ee/glossary",
  "/lv-ee/rights",
  "/en-ee/rights",
  "/en-ee/privacy",
  "/lt-ee/glossary",
  // «куда можно поступить» у Эстонии — пороги TalTech 2027/28 (с 2026-11-28);
  // заполненная форма проверяется в keyboard.spec.ts
  "/et/match",
  "/lv-ee/match",
];

for (const route of LT_ROUTES) {
  test(`нет нарушений axe на ${route}`, async ({ page }) => {
    await page.goto(route);
    const results = await new AxeBuilder({ page }).analyze();
    expect(results.violations, JSON.stringify(results.violations, null, 2)).toEqual([]);
  });
}

// Блок результатов /match появляется только после ввода экзаменов — его не
// видно на пустой странице, а вёрстка там самая сложная (счётчики в <dl>,
// группы, раскрывающийся разбор балла).
for (const locale of LOCALES) {
  test(`нет нарушений axe на /${locale}/match с введёнными экзаменами`, async ({ page }) => {
    await page.goto(`/${locale}/match`);
    const inputs = page.locator('input[inputmode="decimal"]');
    await inputs.nth(0).fill("80");
    await inputs.nth(1).fill("70");
    await inputs.nth(2).fill("60");
    // уровень экзамена выбирается обязательно (решение владельца 2026-10-16)
    const levels = page.locator("main select");
    for (let index = 0; index < 3; index += 1) await levels.nth(index).selectOption("augstakais");
    await page.locator("details summary").first().click();
    // у посчитанных программ ЛУ — ссылка на прошлогодний конкурс (с 2026-10-18)
    await expect(page.locator('main a[href$="#past-admission"]').first()).toBeVisible();
    const results = await new AxeBuilder({ page }).analyze();
    expect(results.violations, JSON.stringify(results.violations, null, 2)).toEqual([]);
  });
}

// То же для Литвы: карточки групп с баллом, раскрытый разбор и раскрытый
// список программ. Форма другая (LtMatchForm), поэтому свой сценарий.
for (const locale of ["lt", "en-lt"] as const) {
  test(`нет нарушений axe на /${locale}/match с введёнными экзаменами`, async ({ page }) => {
    await page.goto(`/${locale}/match`);
    const inputs = page.locator('input[inputmode="decimal"]');
    await inputs.nth(0).fill("80");
    await inputs.nth(1).fill("70");
    await inputs.nth(2).fill("60");
    // курс заранее не выбран — без него литовский и математика в балл не идут
    for (const courseA of await page.locator("label").filter({ hasText: /^A$/ }).all()) await courseA.click();
    await page.locator("details summary").first().click();
    await page.locator("button[aria-controls^='lt-match-programmes-']").first().click();
    const results = await new AxeBuilder({ page }).analyze();
    expect(results.violations, JSON.stringify(results.violations, null, 2)).toEqual([]);
  });
}

// «Мой список» с сохранёнными программами: карточки, галочки «сравнить»
// (пятая и дальше — неактивные) и таблица сравнения. Пустую страницу
// проверяет общий цикл выше, но вся вёрстка появляется только со списком.
for (const locale of LOCALES) {
  test(`нет нарушений axe на /${locale}/favorites с пятью программами`, async ({ page }) => {
    await page.goto(`/${locale}/programmes`);
    const stars = page.locator('main article button[aria-pressed="false"]');
    for (let i = 0; i < 5; i++) await stars.first().click();
    await page.goto(`/${locale}/favorites`);
    await page.locator("table").waitFor();
    await expect(page.locator('main article input[type="checkbox"]:disabled')).toHaveCount(1);
    const results = await new AxeBuilder({ page }).analyze();
    expect(results.violations, JSON.stringify(results.violations, null, 2)).toEqual([]);
  });
}

// Меню шапки на телефоне: общий цикл идёт в широкой раскладке, где шесть
// пунктов стоят строкой, а кнопки «Izvēlne» нет вовсе.
for (const locale of LOCALES) {
  test(`нет нарушений axe на /${locale}/programmes с открытым меню на телефоне`, async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto(`/${locale}/programmes`);
    await page.locator('button[aria-controls="site-menu"]').click();
    await page.locator("#site-menu").waitFor();
    const results = await new AxeBuilder({ page }).analyze();
    expect(results.violations, JSON.stringify(results.violations, null, 2)).toEqual([]);
  });
}

// Телефон (проверка 2026-10-25): страница не шире экрана, а шрифт полей не
// мельче 16px — иначе Safari на iPhone при фокусе увеличивает страницу
// (правило в globals.css).
for (const path of ["/lv/programmes", "/lv/programmes/lu/economics/calculator", "/lv/match", "/lt/programmes/vu/medicina/calculator"]) {
  test(`на телефоне без прокрутки вбок и поля от 16px: ${path}`, async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto(path);
    expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBe(0);
    const sizes = await page
      .locator('main input:not([type="checkbox"]):not([type="radio"]):not([type="hidden"]), main select')
      .evaluateAll((fields) => fields.filter((f) => f.getBoundingClientRect().width > 0).map((f) => parseFloat(getComputedStyle(f).fontSize)));
    expect(sizes.length).toBeGreaterThan(0);
    expect(Math.min(...sizes)).toBeGreaterThanOrEqual(16);
  });
}
