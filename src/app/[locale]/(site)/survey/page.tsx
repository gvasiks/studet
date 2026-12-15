import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { isLocale } from "@/i18n/config";
import { hasFeature } from "@/lib/country";
import { getDictionary } from "@/i18n/dictionaries";
import { buildAlternates } from "@/lib/site";
import { SurveyWizard } from "./SurveyWizard";

export async function generateMetadata({ params }: PageProps<"/[locale]/survey">): Promise<Metadata> {
  const { locale } = await params;
  if (!isLocale(locale)) notFound();
  if (!hasFeature(locale, "survey")) notFound();

  // Вводной строки под заголовком нет (владелец, 2026-11-03), описание —
  // только для поиска: до 2026-12-15 здесь стояло описание главной.
  const dict = await getDictionary(locale);
  return {
    title: dict.survey.title,
    description: dict.survey.metaDescription,
    alternates: buildAlternates("/survey", locale),
  };
}

export default async function SurveyPage({ params }: PageProps<"/[locale]/survey">) {
  const { locale } = await params;
  if (!isLocale(locale)) notFound();
  if (!hasFeature(locale, "survey")) notFound();

  const dict = await getDictionary(locale);

  return <SurveyWizard locale={locale} dict={dict} />;
}
