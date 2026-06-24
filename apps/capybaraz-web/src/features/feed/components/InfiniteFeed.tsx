"use client";

import { useEffect, useRef, useState } from "react";
import { PostCard, type PostPreview } from "./PostCard";
import { PostComposer } from "./PostComposer";

interface FeedPage {
  posts: PostPreview[];
  next_cursor: string | null;
  has_more: boolean;
}

interface InfiniteFeedProps {
  token: string;
}

export function InfiniteFeed({ token }: InfiniteFeedProps) {
  const [pages, setPages] = useState<FeedPage[]>([]);
  const [loading, setLoading] = useState(true);
  const [fetchingMore, setFetchingMore] = useState(false);
  const sentinelRef = useRef<HTMLDivElement>(null);

  async function fetchPage(cursor?: string) {
    const url = `/api/capybaraz/feed${cursor ? `?cursor=${cursor}` : ""}`;
    const res = await fetch(url, {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!res.ok) return null;
    return res.json() as Promise<FeedPage>;
  }

  async function loadFirst() {
    setLoading(true);
    const page = await fetchPage();
    if (page) setPages([page]);
    setLoading(false);
  }

  useEffect(() => { loadFirst(); }, []);

  const lastPage = pages[pages.length - 1];
  const hasMore = lastPage?.has_more ?? false;
  const nextCursor = lastPage?.next_cursor ?? undefined;
  const allPosts = pages.flatMap((p) => p.posts);

  useEffect(() => {
    if (!sentinelRef.current || !hasMore || fetchingMore) return;
    const observer = new IntersectionObserver(async ([entry]) => {
      if (!entry.isIntersecting) return;
      setFetchingMore(true);
      const page = await fetchPage(nextCursor);
      if (page) setPages((prev) => [...prev, page]);
      setFetchingMore(false);
    });
    observer.observe(sentinelRef.current);
    return () => observer.disconnect();
  }, [hasMore, nextCursor, fetchingMore]);

  if (loading) return <div className="py-12 text-center text-zinc-400">Carregando...</div>;

  return (
    <div className="flex flex-col gap-4">
      <PostComposer onCreated={loadFirst} />
      {allPosts.map((post, i) => (
        <PostCard key={post.id} post={post} />
      ))}
      {hasMore && <div ref={sentinelRef} className="h-8" />}
      {fetchingMore && <div className="py-4 text-center text-sm text-zinc-400">Carregando mais...</div>}
      {!hasMore && allPosts.length > 0 && (
        <p className="py-4 text-center text-sm text-zinc-400">Você viu tudo por enquanto!</p>
      )}
    </div>
  );
}
