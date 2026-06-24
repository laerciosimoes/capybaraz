"use client";

import { useState } from "react";

const PLANS = [
  {
    id: "STARTER",
    name: "Starter",
    price: "R$ 97/mês",
    features: ["10 leads por ciclo", "2 anúncios por ciclo", "Badge de profissional"],
  },
  {
    id: "PRO",
    name: "Pro",
    price: "R$ 197/mês",
    features: ["30 leads por ciclo", "10 anúncios por ciclo", "Badge verificado", "Destaque no feed"],
    highlight: true,
  },
  {
    id: "CLINIC",
    name: "Clínica",
    price: "R$ 397/mês",
    features: ["Leads ilimitados", "Anúncios ilimitados", "Suporte prioritário", "Multi-profissional"],
  },
] as const;

interface SubscriptionPlansProps {
  token: string;
}

export function SubscriptionPlans({ token }: SubscriptionPlansProps) {
  const [loading, setLoading] = useState<string | null>(null);

  async function selectPlan(planId: string) {
    setLoading(planId);
    const res = await fetch("/api/finance/checkout", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ plan: planId, product: "capybaraz_professional" }),
    });
    if (res.ok) {
      const { checkout_url } = await res.json();
      window.location.href = checkout_url;
    } else {
      setLoading(null);
    }
  }

  return (
    <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
      {PLANS.map((plan) => (
        <div
          key={plan.id}
          className={`flex flex-col rounded-2xl border p-6 ${
            plan.highlight
              ? "border-[#4E68B7] shadow-lg"
              : "border-zinc-200"
          }`}
        >
          {plan.highlight && (
            <span className="mb-2 self-start rounded-full bg-[#4E68B7] px-3 py-0.5 text-xs font-semibold text-white">
              Mais popular
            </span>
          )}
          <h3 className="font-['Aldrich'] text-xl font-bold text-blue-950">{plan.name}</h3>
          <p className="mt-1 text-2xl font-semibold text-zinc-800">{plan.price}</p>
          <ul className="my-5 flex flex-1 flex-col gap-2">
            {plan.features.map((f) => (
              <li key={f} className="flex items-start gap-2 text-sm text-zinc-600">
                <span className="mt-0.5 text-[#4E68B7]">✓</span> {f}
              </li>
            ))}
          </ul>
          <button
            onClick={() => selectPlan(plan.id)}
            disabled={loading === plan.id}
            className={`rounded-full py-2.5 text-sm font-semibold transition-colors disabled:opacity-50 ${
              plan.highlight
                ? "bg-[#4E68B7] text-white hover:bg-[#4E68B7]/80"
                : "border border-zinc-300 text-zinc-700 hover:border-[#4E68B7] hover:text-[#4E68B7]"
            }`}
          >
            {loading === plan.id ? "Redirecionando..." : "Assinar"}
          </button>
        </div>
      ))}
    </div>
  );
}
