"use client";

import { useState } from "react";
import { useCreateAnswer } from "../hooks/useCreateAnswer";

interface AnswerFormProps {
  postId: string;
  questionAuthorId: string;
  token: string;
  onAnswered: () => void;
}

export function AnswerForm({ postId, questionAuthorId, token, onAnswered }: AnswerFormProps) {
  const [content, setContent] = useState("");
  const { createAnswer, loading, error } = useCreateAnswer();

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!content.trim()) return;
    const result = await createAnswer({ postId, content, questionAuthorId, token });
    if (result) {
      setContent("");
      onAnswered();
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-3">
      <textarea
        value={content}
        onChange={(e) => setContent(e.target.value)}
        placeholder="Compartilhe sua orientação profissional..."
        rows={4}
        className="w-full resize-none rounded-xl border border-zinc-200 px-4 py-3 text-sm text-zinc-800 focus:border-[#4E68B7] focus:outline-none"
        required
      />
      {error && <p className="text-xs text-red-500">{error}</p>}
      <button
        type="submit"
        disabled={loading || !content.trim()}
        className="self-end rounded-full bg-[#4E68B7] px-5 py-2 text-sm font-medium text-white disabled:opacity-50"
      >
        {loading ? "Enviando..." : "Enviar Orientação"}
      </button>
    </form>
  );
}
