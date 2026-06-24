import Link from "next/link";

export interface PostPreview {
  id: string;
  user_id: string;
  type: "QUESTION" | "TIP";
  title: string | null;
  content: string;
  likes_count: number;
  comments_count: number;
  answers_count: number;
  has_professional_answer: boolean;
  created_at: string;
}

interface PostCardProps {
  post: PostPreview;
  displayName?: string;
  avatarUrl?: string | null;
}

export function PostCard({ post, displayName, avatarUrl }: PostCardProps) {
  const typeLabel = post.type === "QUESTION" ? "Pergunta" : "Dica";
  const typeColor = post.type === "QUESTION" ? "bg-blue-100 text-blue-700" : "bg-green-100 text-green-700";

  return (
    <article className="rounded-2xl border border-zinc-200 bg-white p-5 shadow-sm transition-shadow hover:shadow-md">
      <div className="mb-3 flex items-center gap-3">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#4E68B7] text-sm font-bold text-white">
          {avatarUrl ? (
            <img src={avatarUrl} alt={displayName ?? "?"} className="h-full w-full rounded-full object-cover" />
          ) : (
            (displayName?.[0] ?? "?").toUpperCase()
          )}
        </div>
        <div className="flex-1 min-w-0">
          <p className="truncate text-sm font-medium text-zinc-800">{displayName ?? "Usuário"}</p>
          <p className="text-xs text-zinc-400">{new Date(post.created_at).toLocaleDateString("pt-BR")}</p>
        </div>
        <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${typeColor}`}>{typeLabel}</span>
      </div>

      {post.title && (
        <h3 className="mb-1 font-semibold text-zinc-900 line-clamp-1">{post.title}</h3>
      )}
      <p className="mb-4 text-sm text-zinc-600 line-clamp-3">{post.content}</p>

      {post.has_professional_answer && (
        <div className="mb-3 flex items-center gap-1.5">
          <span className="text-xs font-medium text-[#4E68B7]">✓ Orientação Profissional</span>
        </div>
      )}

      <div className="flex items-center justify-between">
        <div className="flex gap-4 text-xs text-zinc-500">
          <span>♥ {post.likes_count}</span>
          <span>💬 {post.comments_count}</span>
          {post.type === "QUESTION" && <span>🩺 {post.answers_count}</span>}
        </div>
        <Link
          href={`/pt/posts/${post.id}`}
          className="text-xs font-medium text-[#4E68B7] hover:underline"
        >
          Ver mais
        </Link>
      </div>
    </article>
  );
}
