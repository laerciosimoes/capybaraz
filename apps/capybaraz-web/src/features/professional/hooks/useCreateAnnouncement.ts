"use client";

import { useState } from "react";

interface AnnouncementPayload {
  type: string;
  title: string;
  content: string;
  external_url?: string;
  expires_at?: string;
}

export function useCreateAnnouncement(token: string) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function createAnnouncement(payload: AnnouncementPayload) {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch("/api/capybaraz/announcements", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail ?? "Erro ao criar anúncio");
      }
      return await res.json();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro desconhecido");
      return null;
    } finally {
      setLoading(false);
    }
  }

  return { createAnnouncement, loading, error };
}
