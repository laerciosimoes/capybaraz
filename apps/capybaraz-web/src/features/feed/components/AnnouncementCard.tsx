"use client";

import { useState } from "react";

const TYPE_LABELS: Record<string, string> = {
  SERVICE: "Serviço",
  PRODUCT: "Produto",
  TELEMEDICINE: "Teleconsulta",
};

interface AnnouncementCardProps {
  announcement: {
    id: string;
    type: string;
    title: string;
    content: string;
    external_url: string | null;
  };
  token?: string;
}

export function AnnouncementCard({ announcement, token }: AnnouncementCardProps) {
  const [clicked, setClicked] = useState(false);

  async function handleClick() {
    if (clicked) return;
    setClicked(true);

    try {
      const headers: HeadersInit = { "Content-Type": "application/json" };
      if (token) headers["Authorization"] = `Bearer ${token}`;

      const res = await fetch(`/api/capybaraz/announcements/${announcement.id}/click`, {
        method: "POST",
        headers,
      });

      if (res.ok && announcement.external_url) {
        window.open(announcement.external_url, "_blank", "noopener,noreferrer");
      } else if (announcement.external_url) {
        window.open(announcement.external_url, "_blank", "noopener,noreferrer");
      }
    } catch {
      if (announcement.external_url) {
        window.open(announcement.external_url, "_blank", "noopener,noreferrer");
      }
    }
  }

  return (
    <article className="rounded-2xl border border-dashed border-[#4E68B7]/40 bg-blue-50/40 p-5">
      <div className="mb-2 flex items-center gap-2">
        <span className="rounded-full bg-[#4E68B7]/10 px-2 py-0.5 text-xs font-medium text-[#4E68B7]">
          Conteúdo Profissional
        </span>
        <span className="text-xs text-zinc-400">{TYPE_LABELS[announcement.type] ?? announcement.type}</span>
      </div>
      <h3 className="mb-1 font-semibold text-zinc-900">{announcement.title}</h3>
      <p className="text-sm text-zinc-600">{announcement.content}</p>
      {announcement.external_url && (
        <button
          onClick={handleClick}
          disabled={clicked}
          className="mt-3 rounded-full border border-[#4E68B7] px-4 py-1.5 text-xs font-medium text-[#4E68B7] hover:bg-[#4E68B7]/10 disabled:opacity-50 transition-colors"
        >
          {clicked ? "Redirecionando..." : "Saiba mais"}
        </button>
      )}
    </article>
  );
}
