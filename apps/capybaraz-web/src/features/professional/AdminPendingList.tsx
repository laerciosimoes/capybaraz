"use client";

import { useEffect, useState } from "react";

interface ProfessionalProfile {
  id: string;
  user_id: string;
  specialties: string[];
  credential_number: string;
  credential_body: string;
  credential_state: string;
  created_at: string;
}

interface AdminPendingListProps {
  token: string;
}

export function AdminPendingList({ token }: AdminPendingListProps) {
  const [profiles, setProfiles] = useState<ProfessionalProfile[]>([]);
  const [loading, setLoading] = useState(true);
  const [rejectionReasons, setRejectionReasons] = useState<Record<string, string>>({});
  const [acting, setActing] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/capybaraz/admin/professionals/pending", {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((r) => r.json())
      .then((data) => { setProfiles(data); setLoading(false); })
      .catch(() => setLoading(false));
  }, [token]);

  async function verify(profileId: string, approve: boolean) {
    setActing(profileId);
    const res = await fetch(`/api/capybaraz/admin/professionals/${profileId}/verify`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ approve, rejection_reason: approve ? null : (rejectionReasons[profileId] || "Documentação inválida") }),
    });
    if (res.ok || res.status === 204) {
      setProfiles((prev) => prev.filter((p) => p.id !== profileId));
    }
    setActing(null);
  }

  if (loading) return <div className="text-zinc-400">Carregando...</div>;
  if (!profiles.length) return <div className="text-zinc-500">Nenhum profissional pendente.</div>;

  return (
    <div className="flex flex-col gap-4">
      {profiles.map((p) => (
        <div key={p.id} className="rounded-2xl border border-zinc-200 bg-white p-5">
          <div className="mb-2 flex items-start justify-between">
            <div>
              <p className="font-semibold text-zinc-800">{p.credential_body} {p.credential_number}/{p.credential_state}</p>
              <p className="text-sm text-zinc-500">{p.specialties.join(", ")}</p>
              <p className="text-xs text-zinc-400">{new Date(p.created_at).toLocaleDateString("pt-BR")}</p>
            </div>
          </div>
          <label className="mb-3 flex flex-col gap-1">
            <span className="text-xs text-zinc-500">Motivo de rejeição (se for rejeitar)</span>
            <input
              type="text"
              value={rejectionReasons[p.id] ?? ""}
              onChange={(e) => setRejectionReasons((prev) => ({ ...prev, [p.id]: e.target.value }))}
              className="rounded-lg border border-zinc-200 px-3 py-1.5 text-sm outline-none"
            />
          </label>
          <div className="flex gap-2">
            <button
              onClick={() => verify(p.id, true)}
              disabled={acting === p.id}
              className="rounded-full bg-green-600 px-4 py-1.5 text-sm font-medium text-white disabled:opacity-50"
            >
              Aprovar
            </button>
            <button
              onClick={() => verify(p.id, false)}
              disabled={acting === p.id}
              className="rounded-full border border-red-500 px-4 py-1.5 text-sm font-medium text-red-600 disabled:opacity-50"
            >
              Rejeitar
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
