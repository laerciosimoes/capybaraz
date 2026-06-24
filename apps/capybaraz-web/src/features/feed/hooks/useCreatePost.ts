"use client";

import { useState } from "react";

interface CreatePostPayload {
  type: "QUESTION" | "TIP";
  content: string;
  title?: string;
}

interface PostResponse {
  id: string;
  type: string;
  content: string;
  title: string | null;
  created_at: string;
}

interface UseCreatePostResult {
  create: (payload: CreatePostPayload) => Promise<PostResponse | null>;
  loading: boolean;
  error: string | null;
}

export function useCreatePost(): UseCreatePostResult {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function create(payload: CreatePostPayload): Promise<PostResponse | null> {
    setLoading(true);
    setError(null);

    const tokenRes = await fetch("/api/auth/token");
    const { token } = await tokenRes.json();

    const res = await fetch("/api/capybaraz/posts", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(payload),
    });

    setLoading(false);

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      setError(data.detail ?? "Erro ao publicar.");
      return null;
    }

    return res.json();
  }

  return { create, loading, error };
}
