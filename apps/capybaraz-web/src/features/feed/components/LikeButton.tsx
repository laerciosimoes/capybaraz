"use client";

import { useState } from "react";

interface LikeButtonProps {
  postId: string;
  initialCount: number;
  token: string;
}

export function LikeButton({ postId, initialCount, token }: LikeButtonProps) {
  const [count, setCount] = useState(initialCount);
  const [liked, setLiked] = useState(false);
  const [loading, setLoading] = useState(false);

  async function toggle() {
    setLoading(true);
    const method = liked ? "DELETE" : "POST";
    const res = await fetch(`/api/capybaraz/posts/${postId}/likes`, {
      method,
      headers: { Authorization: `Bearer ${token}` },
    });
    if (res.ok || res.status === 204) {
      setLiked(!liked);
      setCount((c) => (liked ? c - 1 : c + 1));
    }
    setLoading(false);
  }

  return (
    <button
      onClick={toggle}
      disabled={loading}
      className={`flex items-center gap-1.5 rounded-full px-3 py-1.5 text-sm transition-colors ${
        liked ? "bg-red-50 text-red-500" : "text-zinc-500 hover:bg-zinc-100"
      }`}
    >
      ♥ {count}
    </button>
  );
}
