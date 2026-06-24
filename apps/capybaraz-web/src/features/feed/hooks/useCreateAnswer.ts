"use client";

import { useState } from "react";

interface AnswerPayload {
  postId: string;
  content: string;
  questionAuthorId: string;
  token: string;
}

export function useCreateAnswer() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function createAnswer({ postId, content, questionAuthorId, token }: AnswerPayload) {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`/api/capybaraz/posts/${postId}/answers`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ content, question_author_id: questionAuthorId }),
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail ?? "Erro ao enviar orientação");
      }
      return await res.json();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro desconhecido");
      return null;
    } finally {
      setLoading(false);
    }
  }

  return { createAnswer, loading, error };
}
