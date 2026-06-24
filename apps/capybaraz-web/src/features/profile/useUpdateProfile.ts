"use client";

import { useState } from "react";

interface UpdateProfilePayload {
  display_name?: string;
  bio?: string;
  avatar_url?: string;
  health_interests?: string[];
  is_public?: boolean;
}

interface UseUpdateProfileResult {
  update: (payload: UpdateProfilePayload) => Promise<void>;
  loading: boolean;
  error: string | null;
  success: boolean;
}

export function useUpdateProfile(): UseUpdateProfileResult {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  async function update(payload: UpdateProfilePayload) {
    setLoading(true);
    setError(null);
    setSuccess(false);

    const tokenRes = await fetch("/api/auth/token");
    const { token } = await tokenRes.json();

    const res = await fetch("/api/capybaraz/profile/me", {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(payload),
    });

    setLoading(false);

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      setError(data.detail ?? "Erro ao atualizar perfil.");
      return;
    }

    setSuccess(true);
  }

  return { update, loading, error, success };
}
