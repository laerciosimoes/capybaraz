"use client";

import { useState } from "react";
import { useUpdateProfile } from "./useUpdateProfile";

const HEALTH_INTERESTS = [
  "Nutrição",
  "Exercício Físico",
  "Saúde Mental",
  "Sono",
  "Suplementação",
  "Meditação",
  "Biohacking",
  "Longevidade",
];

interface ProfileEditFormProps {
  initialDisplayName: string;
  initialBio?: string;
  initialAvatarUrl?: string;
  initialHealthInterests?: string[];
  initialIsPublic?: boolean;
}

export function ProfileEditForm({
  initialDisplayName,
  initialBio = "",
  initialAvatarUrl = "",
  initialHealthInterests = [],
  initialIsPublic = true,
}: ProfileEditFormProps) {
  const { update, loading, error, success } = useUpdateProfile();
  const [displayName, setDisplayName] = useState(initialDisplayName);
  const [bio, setBio] = useState(initialBio);
  const [avatarUrl, setAvatarUrl] = useState(initialAvatarUrl);
  const [healthInterests, setHealthInterests] = useState<string[]>(initialHealthInterests);
  const [isPublic, setIsPublic] = useState(initialIsPublic);

  function toggleInterest(interest: string) {
    setHealthInterests((prev) =>
      prev.includes(interest) ? prev.filter((i) => i !== interest) : [...prev, interest],
    );
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await update({ display_name: displayName, bio, avatar_url: avatarUrl, health_interests: healthInterests, is_public: isPublic });
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5">
      {error && (
        <p className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{error}</p>
      )}
      {success && (
        <p className="rounded-lg bg-green-50 px-4 py-3 text-sm text-green-700">Perfil atualizado!</p>
      )}

      <label className="flex flex-col gap-1">
        <span className="text-sm font-medium text-zinc-700">Nome de exibição</span>
        <input
          type="text"
          required
          minLength={2}
          maxLength={100}
          value={displayName}
          onChange={(e) => setDisplayName(e.target.value)}
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7] focus:ring-1 focus:ring-[#4E68B7]"
        />
      </label>

      <label className="flex flex-col gap-1">
        <span className="text-sm font-medium text-zinc-700">Biografia</span>
        <textarea
          maxLength={500}
          rows={3}
          value={bio}
          onChange={(e) => setBio(e.target.value)}
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7] focus:ring-1 focus:ring-[#4E68B7]"
        />
      </label>

      <label className="flex flex-col gap-1">
        <span className="text-sm font-medium text-zinc-700">URL do avatar</span>
        <input
          type="url"
          value={avatarUrl}
          onChange={(e) => setAvatarUrl(e.target.value)}
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7] focus:ring-1 focus:ring-[#4E68B7]"
        />
      </label>

      <fieldset>
        <legend className="mb-2 text-sm font-medium text-zinc-700">Interesses de saúde</legend>
        <div className="flex flex-wrap gap-2">
          {HEALTH_INTERESTS.map((interest) => (
            <button
              key={interest}
              type="button"
              onClick={() => toggleInterest(interest)}
              className={`rounded-full px-3 py-1 text-xs font-medium transition-colors ${
                healthInterests.includes(interest)
                  ? "bg-[#4E68B7] text-white"
                  : "border border-zinc-300 text-zinc-600 hover:border-[#4E68B7]"
              }`}
            >
              {interest}
            </button>
          ))}
        </div>
      </fieldset>

      <label className="flex items-center gap-2">
        <input
          type="checkbox"
          checked={isPublic}
          onChange={(e) => setIsPublic(e.target.checked)}
          className="rounded border-zinc-300"
        />
        <span className="text-sm text-zinc-700">Perfil público</span>
      </label>

      <button
        type="submit"
        disabled={loading}
        className="self-start rounded-full bg-[#4E68B7] px-6 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#4E68B7]/80 disabled:opacity-50"
      >
        {loading ? "Salvando..." : "Salvar alterações"}
      </button>
    </form>
  );
}
