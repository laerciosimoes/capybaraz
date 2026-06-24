"use client";

import { useState } from "react";
import { useMarkLeadContacted } from "../hooks/useMarkLeadContacted";

interface LeadCardProps {
  lead: {
    id: string;
    source: string;
    status: string;
    post_id: string | null;
    announcement_id: string | null;
    created_at: string;
  };
  token: string;
  onStatusChange: (id: string, status: string) => void;
}

export function LeadCard({ lead, token, onStatusChange }: LeadCardProps) {
  const { markContacted, loading } = useMarkLeadContacted(token);
  const [status, setStatus] = useState(lead.status);

  async function handleContact() {
    await markContacted(lead.id);
    setStatus("CONTACTED");
    onStatusChange(lead.id, "CONTACTED");
  }

  const sourceLabel = lead.source === "ANSWER" ? "Resposta a pergunta" : "Clique em anúncio";

  return (
    <div className="rounded-2xl border border-zinc-200 bg-white p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${
              status === "NEW" ? "bg-blue-100 text-blue-700" :
              status === "CONTACTED" ? "bg-green-100 text-green-700" :
              "bg-zinc-100 text-zinc-500"
            }`}>
              {status === "NEW" ? "Novo" : status === "CONTACTED" ? "Contactado" : status}
            </span>
            <span className="text-xs text-zinc-400">{sourceLabel}</span>
          </div>
          <p className="text-xs text-zinc-400">
            {new Date(lead.created_at).toLocaleDateString("pt-BR", {
              day: "2-digit", month: "long", year: "numeric",
            })}
          </p>
          {lead.post_id && (
            <a
              href={`/pt/posts/${lead.post_id}`}
              className="mt-2 block text-xs text-[#4E68B7] hover:underline"
            >
              Ver pergunta original →
            </a>
          )}
        </div>
        {status === "NEW" && (
          <button
            onClick={handleContact}
            disabled={loading}
            className="shrink-0 rounded-full bg-[#4E68B7] px-4 py-1.5 text-xs font-medium text-white disabled:opacity-50"
          >
            {loading ? "..." : "Marcar Contactado"}
          </button>
        )}
      </div>
    </div>
  );
}
