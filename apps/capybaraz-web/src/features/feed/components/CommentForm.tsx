"use client";

import { useState } from "react";

interface Comment {
  id: string;
  user_id: string;
  content: string;
  created_at: string;
}

interface CommentFormProps {
  postId: string;
  token: string;
  onAdded: (comment: Comment) => void;
}

export function CommentForm({ postId, token, onAdded }: CommentFormProps) {
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!content.trim()) return;

    setLoading(true);
    setError(null);

    const res = await fetch(`/api/capybaraz/posts/${postId}/comments`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ content: content.trim() }),
    });

    setLoading(false);

    if (!res.ok) {
      setError("Erro ao adicionar comentário.");
      return;
    }

    const comment = await res.json();
    onAdded(comment);
    setContent("");
  }

  return (
    <form onSubmit={handleSubmit} className="flex gap-2">
      {error && <p className="text-xs text-red-600">{error}</p>}
      <input
        type="text"
        placeholder="Adicionar comentário..."
        maxLength={2000}
        value={content}
        onChange={(e) => setContent(e.target.value)}
        className="flex-1 rounded-full border border-zinc-200 px-4 py-2 text-sm outline-none focus:border-[#4E68B7]"
      />
      <button
        type="submit"
        disabled={loading || !content.trim()}
        className="rounded-full bg-[#4E68B7] px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
      >
        {loading ? "..." : "Enviar"}
      </button>
    </form>
  );
}
