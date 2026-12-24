// Проверка открытого сайта одной командой (день запуска, deploy/README.md).
// Только читает страницы, как обычный посетитель; ничего не меняет.
//
//   node scripts/check-live.mjs                          — https://studypick.eu, снаружи
//   node scripts/check-live.mjs http://127.0.0.1:3000    — изнутри сервера, пока сайт под паролем
//
// Код выхода 1, если хоть одна проверка не прошла.

const base = (process.argv[2] ?? "https://studypick.eu").replace(/\/$/, "");
const outside = base.startsWith("https://");
const OPEN = ["lv", "en-lv", "lt-lv"];
// Литва, Эстония и эстонский язык до своего запуска: переадресация, в конце 404.
// Запустили — перенести адреса в OPEN.
const NOT_YET = ["et-lv", "lt", "en-lt", "lv-lt", "et-lt", "et", "en-ee", "lv-ee", "lt-ee"];
const SAMPLE = 25;

let failed = 0;
function report(ok, name, detail = "") {
  if (!ok) failed += 1;
  console.log(`${ok ? "ок " : "НЕТ"}  ${name}${detail ? ` — ${detail}` : ""}`);
}

async function get(path, redirect = "manual") {
  const url = path.startsWith("http") ? path : base + path;
  try {
    const response = await fetch(url, { redirect, signal: AbortSignal.timeout(20_000) });
    return { status: response.status, headers: response.headers, text: await response.text() };
  } catch (error) {
    return { status: 0, headers: new Headers(), text: "", error: error.cause?.code ?? error.message };
  }
}

const home = await get("/lv");
if (home.status !== 200) {
  const hint = home.status === 401 ? "сайт закрыт паролем" : (home.error ?? `ответ ${home.status}`);
  report(false, "Сайт открывается", hint);
  process.exit(1);
}
report(true, "Сайт открывается");

const robots = (await get("/robots.txt")).text;
report(/^Allow: \/$/m.test(robots) && !/^Disallow: \/$/m.test(robots), "Поисковикам вход разрешён (robots.txt)");
report(/^Sitemap: https:\/\/studypick\.eu\/sitemap\.xml$/m.test(robots), "В robots.txt есть карта сайта");

const sitemap = (await get("/sitemap.xml")).text;
const paths = [...sitemap.matchAll(/<loc>https:\/\/studypick\.eu([^<]*)<\/loc>/g)].map((match) => match[1]);
report(paths.length > 2000, "Карта сайта полная", `${paths.length} адресов`);
const foreign = paths.filter((path) => !OPEN.includes(path.split("/")[1]));
report(foreign.length === 0, "В карте сайта только Латвия", foreign.slice(0, 3).join(", "));

const codes = await Promise.all(NOT_YET.map(async (locale) => [locale, (await get(`/${locale}`, "follow")).status]));
const early = codes.filter(([, status]) => status !== 404);
report(early.length === 0, "Литва, Эстония и эстонский язык закрыты", early.map(([locale, status]) => `/${locale}: ${status}`).join(", "));

// Каждая страница выборки: отвечает, не скрыта от поиска, ведёт на свой адрес.
// Адреса берутся равномерно по всей карте, поэтому попадают разные вузы.
const step = Math.max(1, Math.floor(paths.length / SAMPLE));
const sample = [
  ...OPEN.map((locale) => `/${locale}`),
  "/lv/programmes",
  "/lv/survey",
  "/lv/match",
  "/en-lv/student-permit",
  ...paths.filter((_, index) => index % step === 0),
];
const pages = [];
for (let start = 0; start < sample.length; start += 5) {
  const part = sample.slice(start, start + 5);
  pages.push(...(await Promise.all(part.map(async (path) => ({ path, ...(await get(path)) })))));
}
const list = (items) => items.slice(0, 3).map((page) => `${page.path} (${page.status})`).join(", ");
const broken = pages.filter((page) => page.status !== 200);
report(broken.length === 0, `Страницы выборки открываются (${pages.length})`, list(broken));
const hidden = pages.filter((page) => /noindex/.test(page.text) || /noindex/.test(page.headers.get("x-robots-tag") ?? ""));
report(hidden.length === 0, "Ни одна не скрыта от поиска", list(hidden));
const wrong = pages.filter((page) => !page.text.includes(`rel="canonical" href="https://studypick.eu${page.path}"`));
report(wrong.length === 0, "Канонические адреса верные", list(wrong));

const privacy = (await get("/lv/privacy")).text;
report(privacy !== "" && !/\[PRIVACY_[A-Z_]+\]/.test(privacy), "В политике заполнены имя оператора и почта");

// Ключ счётчика попадает в один из скриптов страницы при сборке.
const scripts = [...new Set([...home.text.matchAll(/src="(\/_next\/[^"]+\.js[^"]*)"/g)].map((match) => match[1]))];
const bodies = await Promise.all(scripts.map(async (path) => (await get(path)).text));
report(bodies.some((body) => /phc_\w{20,}/.test(body)), "Счётчик посещений включён");

const image = await get("/images/share.png");
report(image.status === 200 && image.headers.get("content-type") === "image/png", "Картинка для превью ссылок отдаётся");

const headers = ["content-security-policy", "x-frame-options", "x-content-type-options", "strict-transport-security"];
const missing = headers.filter((name) => !home.headers.has(name));
report(missing.length === 0, "Защитные заголовки на месте", missing.join(", "));

if (outside) {
  const host = base.slice("https://".length);
  const plain = await get(`http://${host}/lv`);
  report(plain.status === 308 && plain.headers.get("location") === `${base}/lv`, "http переводит на https");
  const www = await get(`https://www.${host}/lv`);
  report(www.status === 301 && www.headers.get("location") === `${base}/lv`, "www переводит на основной адрес");
}

console.log(failed === 0 ? "\nВсё в порядке." : `\nНе прошло проверок: ${failed}.`);
process.exitCode = failed === 0 ? 0 : 1;
