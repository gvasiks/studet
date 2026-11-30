import Link from "next/link";
import { countryOf, languageOf, type Locale } from "@/i18n/config";
import type { Dictionary } from "@/i18n/dictionaries";
import { GraduationCapIcon } from "@/components/icons";
import { FavoritesLink, HeaderNav } from "@/components/HeaderNav";
import { LocaleSwitcher, type Tone } from "@/components/LocaleSwitcher";
import { SITE_NAME } from "@/lib/site";

// Два варианта из макетов: светлая липкая шапка на страницах сайта и
// прозрачная поверх тёмной сцены на главной.
export function SiteHeader({ locale, dict, tone }: { locale: Locale; dict: Dictionary; tone: Tone }) {
  const dark = tone === "dark";

  return (
    <>
      <header
        className={
          dark ? "relative z-30" : "sticky top-0 z-30 border-b border-black/5 bg-white/85 backdrop-blur"
        }
      >
        {/* Узкий экран: три языка, логотип и меню со счётчиком должны
            поместиться в 320 px без горизонтальной прокрутки (WCAG 1.4.10).
            Поэтому промежутки там меньше, а название рядом со значком
            появляется только от 360 px — имя сайта остаётся в aria-label. */}
        <div className="page-container flex min-h-[72px] items-center gap-x-2 sm:gap-x-3 xl:gap-x-6">
          <Link href={`/${locale}`} className="flex items-center gap-2.5" aria-label={SITE_NAME}>
            <span className="grid h-8 w-8 place-items-center rounded-[10px] bg-brand text-white">
              <GraduationCapIcon size={18} />
            </span>
            <span
              className={`hidden text-base font-bold tracking-tight min-[360px]:inline sm:text-lg ${dark ? "text-white" : "text-zinc-900"}`}
            >
              {SITE_NAME}
            </span>
          </Link>
          {/* от xl (1280 px) — строка пунктов рядом с логотипом; уже — кнопка
              «Izvēlne» в самом конце строки, после переключателя языка. До
              2026-10-12 граница была lg (1024 px): с четвёртым языком в
              переключателе строка из шести пунктов туда перестала помещаться. */}
          <HeaderNav
            locale={locale}
            tone={tone}
            className="order-last xl:order-none"
            labels={{
              catalog: dict.nav.catalog,
              survey: dict.nav.survey,
              match: dict.nav.match,
              favorites: dict.favorites.navLink,
              glossary: dict.nav.glossary,
              rights: dict.nav.rights,
              menu: dict.nav.menu,
              main: dict.nav.main,
            }}
          />
          <div className="ml-auto flex items-center gap-3">
            {dark && <FavoritesLink locale={locale} label={dict.favorites.navLink} />}
            <LocaleSwitcher locale={locale} label={dict.nav.language} names={dict.nav.languageNames} tone={tone} />
          </div>
        </div>
      </header>
      {/* План 2026-09-21, пункт 14: аудитория Б (иностранные абитуриенты)
          пока не обслуживается — сайт честно говорит об этом на английских
          страницах, а не молчит. Индексацию не закрываем (само по себе это
          не причина для noindex), просто не выдаём каталог и калькулятор за
          нечто большее, чем они есть сегодня.
          У Латвии полоса снята 2026-11-15 (решение Р5, docs/PLAN-FOREIGNERS.md):
          готовы стоимость, документы и путь ВНЖ. У Литвы и Эстонии остаётся:
          путь ВНЖ и документы у них есть, стоимости года нет (текст обновлён 2026-11-30). */}
      {languageOf(locale) === "en" && countryOf(locale) !== "LV" && (
        <div
          role="region"
          aria-label={dict.coverage.label}
          className={dark ? "relative z-20 bg-amber-400/95" : "bg-amber-50"}
        >
          <p
            className={`page-container py-2 text-center text-xs leading-relaxed ${
              dark ? "text-amber-950" : "text-amber-900"
            }`}
          >
            {dict.coverage.notice}
          </p>
        </div>
      )}
    </>
  );
}
