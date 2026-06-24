import Link from "next/link";
import { getTranslations } from "next-intl/server";

export async function PlansTeaser() {
  const t = await getTranslations("landing.plans");

  const plans = [
    {
      key: "starter",
      name: t("starter.name"),
      leads: t("starter.leads"),
      announcements: t("starter.announcements"),
      highlight: t("starter.highlight"),
      featured: false,
    },
    {
      key: "pro",
      name: t("pro.name"),
      leads: t("pro.leads"),
      announcements: t("pro.announcements"),
      highlight: t("pro.highlight"),
      featured: true,
    },
    {
      key: "clinic",
      name: t("clinic.name"),
      leads: t("clinic.leads"),
      announcements: t("clinic.announcements"),
      highlight: t("clinic.highlight"),
      featured: false,
    },
  ];

  return (
    <section className="w-full bg-zinc-50 px-6 py-16">
      <div className="mx-auto max-w-4xl">
        <h2 className="mb-2 text-center font-['Aldrich'] text-3xl font-bold text-blue-950">
          {t("title")}
        </h2>
        <p className="mb-10 text-center text-zinc-500">{t("subtitle")}</p>

        <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
          {plans.map((plan) => (
            <div
              key={plan.key}
              className={`flex flex-col rounded-2xl border p-6 ${
                plan.featured
                  ? "border-[#4E68B7] bg-blue-950 text-white shadow-lg"
                  : "border-zinc-200 bg-white text-zinc-800"
              }`}
            >
              <span
                className={`mb-3 inline-block self-start rounded-full px-3 py-1 text-xs font-medium ${
                  plan.featured
                    ? "bg-[#4E68B7] text-white"
                    : "bg-zinc-100 text-zinc-600"
                }`}
              >
                {plan.highlight}
              </span>
              <h3 className="mb-4 font-['Aldrich'] text-xl font-bold">{plan.name}</h3>
              <ul className="flex flex-col gap-2 text-sm">
                <li className="flex items-center gap-2">
                  <span className="text-[#4E68B7]">✓</span>
                  {plan.leads}
                </li>
                <li className="flex items-center gap-2">
                  <span className="text-[#4E68B7]">✓</span>
                  {plan.announcements}
                </li>
              </ul>
            </div>
          ))}
        </div>

        <div className="mt-8 flex justify-center">
          <Link
            href="/pt/profissionais/assinar"
            className="rounded-full bg-[#4E68B7] px-8 py-3 text-base font-semibold text-white transition-colors hover:bg-[#4E68B7]/80"
          >
            {t("cta")}
          </Link>
        </div>
      </div>
    </section>
  );
}
