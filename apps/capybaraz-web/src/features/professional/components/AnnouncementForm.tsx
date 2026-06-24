"use client";

import { useState } from "react";
import { useCreateAnnouncement } from "../hooks/useCreateAnnouncement";

const TYPES = [
  { value: "SERVICE", label: "Serviço" },
  { value: "PRODUCT", label: "Produto" },
  { value: "TELEMEDICINE", label: "Teleconsulta" },
];

interface AnnouncementFormProps {
  token: string;
  onCreated: () => void;
}

export function AnnouncementForm({ token, onCreated }: AnnouncementFormProps) {
  const [type, setType] = useState("SERVICE");
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [externalUrl, setExternalUrl] = useState("");
  const [expiresAt, setExpiresAt] = useState("");
  const { createAnnouncement, loading, error } = useCreateAnnouncement(token);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const result = await createAnnouncement({
      type,
      title,
      content,
      external_url: externalUrl || undefined,
      expires_at: expiresAt || undefined,
    });
    if (result) {
      setTitle("");
      setContent("");
      setExternalUrl("");
      setExpiresAt("");
      onCreated();
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      <div>
        <label className="mb-1 block text-xs font-medium text-zinc-600">Tipo</label>
        <div className="flex gap-2">
          {TYPES.map((t) => (
            <button
              key={t.value}
              type="button"
              onClick={() => setType(t.value)}
              className={`rounded-full px-3 py-1 text-xs font-medium transition-colors ${
                type === t.value
                  ? "bg-[#4E68B7] text-white"
                  : "bg-zinc-100 text-zinc-600 hover:bg-zinc-200"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className="mb-1 block text-xs font-medium text-zinc-600">Título</label>
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Título do anúncio"
          maxLength={120}
          required
          className="w-full rounded-xl border border-zinc-200 px-4 py-2 text-sm focus:border-[#4E68B7] focus:outline-none"
        />
      </div>

      <div>
        <label className="mb-1 block text-xs font-medium text-zinc-600">Descrição</label>
        <textarea
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Descreva seu serviço, produto ou teleconsulta..."
          rows={3}
          required
          className="w-full resize-none rounded-xl border border-zinc-200 px-4 py-2 text-sm focus:border-[#4E68B7] focus:outline-none"
        />
      </div>

      <div>
        <label className="mb-1 block text-xs font-medium text-zinc-600">Link externo (opcional)</label>
        <input
          type="url"
          value={externalUrl}
          onChange={(e) => setExternalUrl(e.target.value)}
          placeholder="https://..."
          className="w-full rounded-xl border border-zinc-200 px-4 py-2 text-sm focus:border-[#4E68B7] focus:outline-none"
        />
      </div>

      <div>
        <label className="mb-1 block text-xs font-medium text-zinc-600">Expira em (opcional)</label>
        <input
          type="datetime-local"
          value={expiresAt}
          onChange={(e) => setExpiresAt(e.target.value)}
          className="w-full rounded-xl border border-zinc-200 px-4 py-2 text-sm focus:border-[#4E68B7] focus:outline-none"
        />
      </div>

      {error && <p className="text-xs text-red-500">{error}</p>}

      <button
        type="submit"
        disabled={loading || !title.trim() || !content.trim()}
        className="self-end rounded-full bg-[#172554] px-6 py-2 text-sm font-medium text-white disabled:opacity-50"
      >
        {loading ? "Publicando..." : "Publicar Anúncio"}
      </button>
    </form>
  );
}
