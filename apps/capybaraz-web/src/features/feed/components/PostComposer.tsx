"use client";

import { useState } from "react";
import { useCreatePost } from "../hooks/useCreatePost";

type PostType = "QUESTION" | "TIP";

interface PostComposerProps {
  onCreated?: () => void;
}

export function PostComposer({ onCreated }: PostComposerProps) {
  const { create, loading, error } = useCreatePost();
  const [type, setType] = useState<PostType>("QUESTION");
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!content.trim()) return;

    const result = await create({ type, title: title.trim() || undefined, content: content.trim() });
    if (result) {
      setTitle("");
      setContent("");
      onCreated?.();
    }
  }

  return (
    <div className="rounded-2xl border border-zinc-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex gap-1 rounded-full bg-zinc-100 p-1">
        {(["QUESTION", "TIP"] as PostType[]).map((t) => (
          <button
            key={t}
            type="button"
            onClick={() => setType(t)}
            className={`flex-1 rounded-full py-1.5 text-sm font-medium transition-colors ${
              type === t ? "bg-white text-blue-950 shadow-sm" : "text-zinc-500 hover:text-zinc-700"
            }`}
          >
            {t === "QUESTION" ? "Pergunta" : "Dica"}
          </button>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="flex flex-col gap-3">
        {error && <p className="text-sm text-red-600">{error}</p>}

        <input
          type="text"
          placeholder="Título (opcional)"
          maxLength={200}
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="rounded-lg border border-zinc-200 px-3 py-2 text-sm outline-none focus:border-[#4E68B7] focus:ring-1 focus:ring-[#4E68B7]"
        />

        <textarea
          required
          placeholder={type === "QUESTION" ? "Descreva sua pergunta..." : "Compartilhe sua dica..."}
          rows={3}
          maxLength={5000}
          value={content}
          onChange={(e) => setContent(e.target.value)}
          className="rounded-lg border border-zinc-200 px-3 py-2 text-sm outline-none focus:border-[#4E68B7] focus:ring-1 focus:ring-[#4E68B7]"
        />

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading || !content.trim()}
            className="rounded-full bg-[#4E68B7] px-5 py-2 text-sm font-semibold text-white transition-colors hover:bg-[#4E68B7]/80 disabled:opacity-50"
          >
            {loading ? "Publicando..." : "Publicar"}
          </button>
        </div>
      </form>
    </div>
  );
}
