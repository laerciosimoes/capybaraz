"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";

const PURPOSES = [
  "platform_usage",
  "health_data_processing",
  "lead_generation",
  "marketing_communications",
] as const;

type Purpose = (typeof PURPOSES)[number];

interface ConsentState {
  platform_usage: boolean;
  health_data_processing: boolean;
  lead_generation: boolean;
  marketing_communications: boolean;
}

interface ConsentBannerProps {
  onDismiss: () => void;
  token: string;
}

export function ConsentBanner({ onDismiss, token }: ConsentBannerProps) {
  const t = useTranslations("lgpd");
  const [consents, setConsents] = useState<ConsentState>({
    platform_usage: true,
    health_data_processing: false,
    lead_generation: false,
    marketing_communications: false,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function toggle(purpose: Purpose) {
    if (purpose === "platform_usage") return;
    setConsents((prev) => ({ ...prev, [purpose]: !prev[purpose] }));
  }

  async function handleSave() {
    setLoading(true);
    setError(null);

    for (const purpose of PURPOSES) {
      const res = await fetch("/api/capybaraz/lgpd/consent", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ purpose, granted: consents[purpose] }),
      });
      if (!res.ok) {
        setError("Erro ao salvar consentimento.");
        setLoading(false);
        return;
      }
    }

    setLoading(false);
    document.cookie = "lgpd_consent_saved=1; path=/; max-age=31536000; SameSite=Strict";
    onDismiss();
  }

  return (
    <div className="fixed inset-x-0 bottom-0 z-50 border-t border-zinc-200 bg-white p-6 shadow-2xl">
      <div className="mx-auto max-w-2xl">
        <h2 className="mb-2 font-['Aldrich'] text-lg font-bold text-blue-950">{t("consentTitle")}</h2>
        <p className="mb-4 text-sm text-zinc-600">{t("consentDescription")}</p>

        {error && <p className="mb-3 text-sm text-red-600">{error}</p>}

        <div className="mb-6 flex flex-col gap-3">
          {PURPOSES.map((purpose) => (
            <label key={purpose} className="flex items-start gap-3">
              <input
                type="checkbox"
                checked={consents[purpose]}
                disabled={purpose === "platform_usage"}
                onChange={() => toggle(purpose)}
                className="mt-0.5 rounded border-zinc-300"
              />
              <span className="text-sm text-zinc-700">
                {t(`purposes.${purpose}`)}
                {purpose === "platform_usage" && (
                  <span className="ml-1 text-xs text-zinc-400">(obrigatório)</span>
                )}
              </span>
            </label>
          ))}
        </div>

        <button
          onClick={handleSave}
          disabled={loading}
          className="rounded-full bg-[#4E68B7] px-6 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#4E68B7]/80 disabled:opacity-50"
        >
          {loading ? "Salvando..." : "Salvar preferências"}
        </button>
      </div>
    </div>
  );
}
