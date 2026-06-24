"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";

const PURPOSES = [
  "platform_usage",
  "health_data_processing",
  "lead_generation",
  "marketing_communications",
] as const;

type Purpose = (typeof PURPOSES)[number];

interface ConsentEntry {
  purpose: Purpose;
  granted: boolean;
}

interface LGPDPageProps {
  token: string;
}

export function LGPDPage({ token }: LGPDPageProps) {
  const t = useTranslations("lgpd");
  const [consents, setConsents] = useState<ConsentEntry[]>([]);
  const [requestStatus, setRequestStatus] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("/api/capybaraz/lgpd/consents", {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((r) => r.json())
      .then((data) => {
        setConsents(data.consents ?? []);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [token]);

  async function toggleConsent(purpose: Purpose, current: boolean) {
    if (purpose === "platform_usage") return;
    const res = await fetch("/api/capybaraz/lgpd/consent", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ purpose, granted: !current }),
    });
    if (res.ok) {
      setConsents((prev) =>
        prev.map((c) => (c.purpose === purpose ? { ...c, granted: !current } : c)),
      );
    }
  }

  async function requestExport() {
    const res = await fetch("/api/capybaraz/lgpd/request/export", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    });
    const data = await res.json();
    if (res.ok) {
      setRequestStatus(t("requestSent", { deadline: new Date(data.deadline_at).toLocaleDateString("pt-BR") }));
    } else {
      setRequestStatus(data.detail ?? "Erro ao solicitar exportação.");
    }
  }

  async function requestDeletion() {
    if (!confirm(t("deleteDescription"))) return;
    const res = await fetch("/api/capybaraz/lgpd/request/deletion", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    });
    const data = await res.json();
    if (res.ok) {
      setRequestStatus(t("requestSent", { deadline: new Date(data.deadline_at).toLocaleDateString("pt-BR") }));
    } else {
      setRequestStatus(data.detail ?? "Erro ao solicitar exclusão.");
    }
  }

  if (loading) return <div className="py-12 text-center text-zinc-500">Carregando...</div>;

  const consentMap = Object.fromEntries(consents.map((c) => [c.purpose, c.granted]));

  return (
    <div className="mx-auto max-w-xl py-12">
      <h1 className="mb-6 font-['Aldrich'] text-2xl font-bold text-blue-950">{t("title")}</h1>

      {requestStatus && (
        <p className="mb-6 rounded-lg bg-green-50 px-4 py-3 text-sm text-green-700">{requestStatus}</p>
      )}

      <section className="mb-8">
        <h2 className="mb-4 text-base font-semibold text-zinc-800">Seus consentimentos</h2>
        <div className="flex flex-col gap-3">
          {PURPOSES.map((purpose) => (
            <label key={purpose} className="flex items-center justify-between rounded-xl border border-zinc-200 px-4 py-3">
              <span className="text-sm text-zinc-700">{t(`purposes.${purpose}`)}</span>
              <input
                type="checkbox"
                checked={consentMap[purpose] ?? false}
                disabled={purpose === "platform_usage"}
                onChange={() => toggleConsent(purpose, consentMap[purpose] ?? false)}
                className="rounded border-zinc-300"
              />
            </label>
          ))}
        </div>
      </section>

      <section className="flex flex-col gap-4">
        <h2 className="text-base font-semibold text-zinc-800">Seus direitos LGPD</h2>

        <div className="rounded-xl border border-zinc-200 p-4">
          <p className="mb-3 text-sm text-zinc-600">{t("exportDescription")}</p>
          <button
            onClick={requestExport}
            className="rounded-full border border-[#4E68B7] px-5 py-2 text-sm font-medium text-[#4E68B7] transition-colors hover:bg-[#4E68B7]/10"
          >
            {t("export")}
          </button>
        </div>

        <div className="rounded-xl border border-red-200 bg-red-50/50 p-4">
          <p className="mb-3 text-sm text-red-700">{t("deleteDescription")}</p>
          <button
            onClick={requestDeletion}
            className="rounded-full border border-red-500 px-5 py-2 text-sm font-medium text-red-600 transition-colors hover:bg-red-50"
          >
            {t("delete")}
          </button>
        </div>
      </section>
    </div>
  );
}
