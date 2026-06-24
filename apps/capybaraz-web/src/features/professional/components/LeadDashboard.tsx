"use client";

import { useState } from "react";
import { LeadCard } from "./LeadCard";
import { LeadQuotaBanner } from "./LeadQuotaBanner";

interface Lead {
  id: string;
  source: string;
  status: string;
  post_id: string | null;
  announcement_id: string | null;
  created_at: string;
}

type Tab = "all" | "NEW" | "CONTACTED";

interface LeadDashboardProps {
  initialLeads: Lead[];
  usedThisCycle: number;
  cycleLimit: number | null;
  token: string;
}

export function LeadDashboard({ initialLeads, usedThisCycle, cycleLimit, token }: LeadDashboardProps) {
  const [leads, setLeads] = useState<Lead[]>(initialLeads);
  const [tab, setTab] = useState<Tab>("all");

  function handleStatusChange(id: string, status: string) {
    setLeads((prev) => prev.map((l) => (l.id === id ? { ...l, status } : l)));
  }

  const filtered = tab === "all" ? leads : leads.filter((l) => l.status === tab);

  const tabs: { key: Tab; label: string }[] = [
    { key: "all", label: "Todos" },
    { key: "NEW", label: "Novos" },
    { key: "CONTACTED", label: "Contactados" },
  ];

  return (
    <div className="flex flex-col gap-6">
      <LeadQuotaBanner used={usedThisCycle} limit={cycleLimit} />

      <div className="flex gap-2">
        {tabs.map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setTab(key)}
            className={`rounded-full px-4 py-1.5 text-sm font-medium transition-colors ${
              tab === key
                ? "bg-[#172554] text-white"
                : "bg-zinc-100 text-zinc-600 hover:bg-zinc-200"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {filtered.length === 0 ? (
        <p className="rounded-2xl border border-zinc-100 bg-zinc-50 px-6 py-10 text-center text-sm text-zinc-400">
          Nenhum lead encontrado.
        </p>
      ) : (
        <div className="flex flex-col gap-3">
          {filtered.map((lead) => (
            <LeadCard key={lead.id} lead={lead} token={token} onStatusChange={handleStatusChange} />
          ))}
        </div>
      )}
    </div>
  );
}
