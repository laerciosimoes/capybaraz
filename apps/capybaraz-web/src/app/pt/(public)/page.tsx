import Link from "next/link";
import Image from "next/image";
import { getTranslations } from "next-intl/server";
import { PostCard, type PostPreview } from "@/src/features/feed/components/PostCard";
import { PlansTeaser } from "@/src/features/professional/components/PlansTeaser";

async function getFeedPreview(): Promise<PostPreview[]> {
  try {
    const res = await fetch(
      `${process.env.INTERNAL_API_URL ?? "http://capybaraz-community:8011"}/feed/preview`,
      { next: { revalidate: 60 } },
    );
    if (!res.ok) return [];
    const data = await res.json();
    return data.posts ?? [];
  } catch {
    return [];
  }
}

export default async function LandingPage() {
  const t = await getTranslations();
  const previewPosts = await getFeedPreview();

  return (
    <main className="flex min-h-screen flex-col bg-zinc-50">
      {/* Navbar */}
      <nav className="flex w-full items-center justify-between bg-[#2B7D4B] px-6 py-4">
        <div className="flex items-center gap-3">
          <Image src="/capybaraz.png" alt="Capybaraz" width={36} height={36} />
          <span className="font-['Aldrich'] text-xl font-bold text-white">{t("app.name")}</span>
        </div>
        <div className="flex gap-3">
          <Link
            href="/pt/login"
            className="rounded-full border border-white/30 px-5 py-2 text-sm font-medium text-white transition-colors hover:bg-white/10"
          >
            {t("auth.login")}
          </Link>
          <Link
            href="/pt/cadastro"
            className="rounded-full bg-[#52B788] px-5 py-2 text-sm font-medium text-white transition-colors hover:bg-[#52B788]/80"
          >
            {t("auth.register")}
          </Link>
        </div>
      </nav>

      {/* Hero */}
      <section className="flex w-full flex-col items-center bg-[#2B7D4B] px-6 py-20 text-center">
        <h1 className="font-['Aldrich'] text-4xl font-bold text-white md:text-5xl">
          {t("app.tagline")}
        </h1>
        <p className="mt-4 max-w-lg text-lg text-white/70">{t("landing.hero.subtitle")}</p>
        <div className="mt-8 flex flex-wrap justify-center gap-4">
          <Link
            href="/pt/cadastro"
            className="rounded-full bg-[#4E68B7] px-8 py-3 text-base font-semibold text-white transition-colors hover:bg-[#4E68B7]/80"
          >
            {t("feed.preview.ctaButton")}
          </Link>
          <Link
            href="/pt/profissionais/assinar"
            className="rounded-full border border-white/40 px-8 py-3 text-base font-medium text-white transition-colors hover:bg-white/10"
          >
            {t("landing.hero.ctaProfessional")}
          </Link>
        </div>
      </section>

      {/* Dual value propositions */}
      <section className="w-full px-6 py-16">
        <div className="mx-auto grid max-w-4xl grid-cols-1 gap-8 md:grid-cols-2">
          <div className="rounded-2xl border border-zinc-200 bg-white p-8">
            <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-[#E8F5E9]">
              <span className="text-2xl">🌱</span>
            </div>
            <h2 className="mb-4 font-['Aldrich'] text-xl font-bold text-[#2B7D4B]">
              {t("landing.forUsers.title")}
            </h2>
            <ul className="flex flex-col gap-3 text-zinc-600">
              <li className="flex items-start gap-2">
                <span className="mt-0.5 text-[#52B788]">✓</span>
                {t("landing.forUsers.benefit1")}
              </li>
              <li className="flex items-start gap-2">
                <span className="mt-0.5 text-[#52B788]">✓</span>
                {t("landing.forUsers.benefit2")}
              </li>
              <li className="flex items-start gap-2">
                <span className="mt-0.5 text-[#52B788]">✓</span>
                {t("landing.forUsers.benefit3")}
              </li>
            </ul>
            <Link
              href="/pt/cadastro"
              className="mt-6 inline-block rounded-full bg-[#2B7D4B] px-6 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#1f5a37]"
            >
              {t("feed.preview.ctaButton")}
            </Link>
          </div>

          <div className="rounded-2xl border border-[#52B788]/30 bg-[#2B7D4B] p-8 text-white">
            <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-[#52B788]/20">
              <span className="text-2xl">🩺</span>
            </div>
            <h2 className="mb-4 font-['Aldrich'] text-xl font-bold">
              {t("landing.forProfessionals.title")}
            </h2>
            <ul className="flex flex-col gap-3 text-white/80">
              <li className="flex items-start gap-2">
                <span className="mt-0.5 text-[#52B788]">✓</span>
                {t("landing.forProfessionals.benefit1")}
              </li>
              <li className="flex items-start gap-2">
                <span className="mt-0.5 text-[#52B788]">✓</span>
                {t("landing.forProfessionals.benefit2")}
              </li>
              <li className="flex items-start gap-2">
                <span className="mt-0.5 text-[#52B788]">✓</span>
                {t("landing.forProfessionals.benefit3")}
              </li>
            </ul>
            <Link
              href="/pt/profissionais/assinar"
              className="mt-6 inline-block rounded-full bg-[#52B788] px-6 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#52B788]/80"
            >
              {t("landing.hero.ctaProfessional")}
            </Link>
          </div>
        </div>
      </section>

      {/* Feed preview */}
      <section className="mx-auto w-full max-w-2xl px-4 pb-12">
        <h2 className="mb-6 text-center text-lg font-semibold text-zinc-700">
          {t("feed.preview.title")}
        </h2>

        {previewPosts.length > 0 ? (
          <div className="flex flex-col gap-4">
            {previewPosts.map((post) => (
              <PostCard key={post.id} post={post} />
            ))}
          </div>
        ) : (
          <p className="text-center text-zinc-400">{t("feed.empty")}</p>
        )}

        <div className="mt-8 flex flex-col items-center gap-3 rounded-2xl bg-[#2B7D4B] p-8 text-center">
          <p className="font-medium text-white">{t("feed.preview.cta")}</p>
          <Link
            href="/pt/cadastro"
            className="rounded-full bg-[#4E68B7] px-8 py-3 text-base font-semibold text-white transition-colors hover:bg-[#4E68B7]/80"
          >
            {t("feed.preview.ctaButton")}
          </Link>
        </div>
      </section>

      {/* How it works — free users */}
      <section className="w-full bg-white px-6 py-16">
        <div className="mx-auto max-w-4xl">
          <h2 className="mb-10 text-center font-['Aldrich'] text-3xl font-bold text-[#2B7D4B]">
            {t("landing.howItWorks.usersTitle")}
          </h2>
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
            {(
              [
                { step: "1", label: t("landing.howItWorks.usersStep1") },
                { step: "2", label: t("landing.howItWorks.usersStep2") },
                { step: "3", label: t("landing.howItWorks.usersStep3") },
              ] as const
            ).map(({ step, label }) => (
              <div key={step} className="flex flex-col items-center gap-3 text-center">
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-[#2B7D4B] font-['Aldrich'] text-lg font-bold text-white">
                  {step}
                </div>
                <p className="text-zinc-700">{label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works — professionals */}
      <section className="w-full bg-[#2B7D4B] px-6 py-16">
        <div className="mx-auto max-w-4xl">
          <h2 className="mb-10 text-center font-['Aldrich'] text-3xl font-bold text-white">
            {t("landing.howItWorks.professionalsTitle")}
          </h2>
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
            {(
              [
                { step: "1", label: t("landing.howItWorks.professionalsStep1") },
                { step: "2", label: t("landing.howItWorks.professionalsStep2") },
                { step: "3", label: t("landing.howItWorks.professionalsStep3") },
              ] as const
            ).map(({ step, label }) => (
              <div key={step} className="flex flex-col items-center gap-3 text-center">
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-[#52B788] font-['Aldrich'] text-lg font-bold text-white">
                  {step}
                </div>
                <p className="text-white/80">{label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Plans teaser */}
      <PlansTeaser />

      {/* Trust / LGPD */}
      <section className="w-full bg-white px-6 py-16">
        <div className="mx-auto max-w-3xl text-center">
          <h2 className="mb-4 font-['Aldrich'] text-3xl font-bold text-[#2B7D4B]">
            {t("landing.trust.title")}
          </h2>
          <p className="mb-8 text-zinc-600">{t("landing.trust.description")}</p>
          <div className="flex flex-wrap justify-center gap-3">
            {(
              [
                t("landing.trust.badge1"),
                t("landing.trust.badge2"),
                t("landing.trust.badge3"),
                t("landing.trust.badge4"),
              ] as const
            ).map((badge) => (
              <span
                key={badge}
                className="rounded-full border border-[#2B7D4B]/20 bg-[#E8F5E9] px-4 py-1.5 text-sm font-medium text-[#2B7D4B]"
              >
                {badge}
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="w-full bg-[#52B788] px-6 py-16 text-center">
        <h2 className="mb-3 font-['Aldrich'] text-3xl font-bold text-white">
          {t("landing.finalCta.title")}
        </h2>
        <p className="mb-8 text-white/80">{t("landing.finalCta.subtitle")}</p>
        <Link
          href="/pt/cadastro"
          className="rounded-full bg-white px-10 py-3 text-base font-bold text-[#52B788] transition-colors hover:bg-white/90"
        >
          {t("landing.finalCta.button")}
        </Link>
      </section>

      {/* Footer */}
      <footer className="w-full bg-[#2B7D4B] px-6 py-8 text-center text-sm text-white/60">
        <div className="mx-auto flex max-w-4xl flex-wrap justify-center gap-6 pb-4">
          <Link href="/pt/lgpd" className="hover:text-white">
            {t("landing.footer.lgpd")}
          </Link>
          <Link href="/pt/lgpd" className="hover:text-white">
            {t("landing.footer.privacy")}
          </Link>
          <a href="mailto:dpo@capybaraz.com.br" className="hover:text-white">
            {t("landing.footer.dpo")}
          </a>
          <Link href="/pt/login" className="hover:text-white">
            {t("auth.login")}
          </Link>
        </div>
        <p>
          © {new Date().getFullYear()} {t("app.name")}. {t("landing.footer.rights")}
        </p>
      </footer>
    </main>
  );
}
