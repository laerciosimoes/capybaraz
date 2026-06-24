"use client";

import { useState } from "react";
import { LikeButton } from "./LikeButton";
import { CommentForm } from "./CommentForm";
import { AnswerForm } from "./AnswerForm";

interface Comment {
  id: string;
  user_id: string;
  content: string;
  created_at: string;
}

interface Answer {
  id: string;
  professional_id: string;
  content: string;
  created_at: string;
}

interface PostDetailProps {
  post: {
    id: string;
    user_id: string;
    type: string;
    title: string | null;
    content: string;
    likes_count: number;
    comments_count: number;
    answers_count: number;
    has_professional_answer: boolean;
    created_at: string;
    answers?: Answer[];
  };
  token: string;
  initialComments?: Comment[];
  canAnswer?: boolean;
  questionAuthorId?: string;
}

export function PostDetail({
  post,
  token,
  initialComments = [],
  canAnswer = false,
  questionAuthorId,
}: PostDetailProps) {
  const [comments, setComments] = useState<Comment[]>(initialComments);
  const [hasProfAnswer, setHasProfAnswer] = useState(post.has_professional_answer);
  const [answers, setAnswers] = useState<Answer[]>(post.answers ?? []);

  function addComment(comment: Comment) {
    setComments((prev) => [...prev, comment]);
  }

  function handleAnswered() {
    setHasProfAnswer(true);
  }

  return (
    <div className="flex flex-col gap-6">
      <article className="rounded-2xl border border-zinc-200 bg-white p-6">
        <div className="mb-2 flex items-center gap-2">
          <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${
            post.type === "QUESTION" ? "bg-blue-100 text-blue-700" : "bg-green-100 text-green-700"
          }`}>
            {post.type === "QUESTION" ? "Pergunta" : "Dica"}
          </span>
          {hasProfAnswer && (
            <span className="text-xs font-medium text-[#4E68B7]">✓ Orientação Profissional</span>
          )}
        </div>

        {post.title && (
          <h1 className="mb-3 text-xl font-bold text-zinc-900">{post.title}</h1>
        )}
        <p className="whitespace-pre-wrap text-zinc-700">{post.content}</p>

        <div className="mt-5 flex items-center gap-3 border-t border-zinc-100 pt-4">
          <LikeButton postId={post.id} initialCount={post.likes_count} token={token} />
          <span className="text-sm text-zinc-500">💬 {post.comments_count}</span>
          {post.type === "QUESTION" && (
            <span className="text-sm text-zinc-500">🩺 {post.answers_count}</span>
          )}
        </div>
      </article>

      {answers.length > 0 && (
        <section className="rounded-2xl border border-[#4E68B7]/20 bg-blue-50 p-6">
          <h2 className="mb-4 font-semibold text-[#172554]">
            Orientações Profissionais ({answers.length})
          </h2>
          <div className="flex flex-col gap-3">
            {answers.map((a) => (
              <div key={a.id} className="rounded-xl border border-[#4E68B7]/30 bg-white px-4 py-3">
                <div className="mb-1 flex items-center gap-1">
                  <span className="text-xs font-medium text-[#4E68B7]">🩺 Profissional de Saúde</span>
                </div>
                <p className="text-sm text-zinc-700">{a.content}</p>
                <p className="mt-1 text-xs text-zinc-400">
                  {new Date(a.created_at).toLocaleDateString("pt-BR")}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {canAnswer && post.type === "QUESTION" && questionAuthorId && (
        <section className="rounded-2xl border border-[#4E68B7]/30 bg-white p-6">
          <h2 className="mb-4 font-semibold text-zinc-800">Enviar Orientação Profissional</h2>
          <AnswerForm
            postId={post.id}
            questionAuthorId={questionAuthorId}
            token={token}
            onAnswered={handleAnswered}
          />
        </section>
      )}

      <section className="rounded-2xl border border-zinc-200 bg-white p-6">
        <h2 className="mb-4 font-semibold text-zinc-800">Comentários ({comments.length})</h2>
        {comments.length > 0 ? (
          <div className="mb-4 flex flex-col gap-3">
            {comments.map((c) => (
              <div key={c.id} className="rounded-xl bg-zinc-50 px-4 py-3">
                <p className="text-sm text-zinc-700">{c.content}</p>
                <p className="mt-1 text-xs text-zinc-400">
                  {new Date(c.created_at).toLocaleDateString("pt-BR")}
                </p>
              </div>
            ))}
          </div>
        ) : (
          <p className="mb-4 text-sm text-zinc-400">Nenhum comentário ainda.</p>
        )}
        <CommentForm postId={post.id} token={token} onAdded={addComment} />
      </section>
    </div>
  );
}
