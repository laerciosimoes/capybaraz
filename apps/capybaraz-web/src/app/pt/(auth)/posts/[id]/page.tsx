import { cookies } from "next/headers";
import { notFound, redirect } from "next/navigation";
import { PostDetail } from "@/src/features/feed/components/PostDetail";

interface PostDetailPageProps {
  params: Promise<{ id: string }>;
}

export default async function PostDetailPage({ params }: PostDetailPageProps) {
  const { id } = await params;
  const cookieStore = await cookies();
  const token = cookieStore.get("auth_token")?.value;

  if (!token) redirect("/pt/login");

  const base = process.env.INTERNAL_API_URL ?? "http://capybaraz-community:8011";
  const headers = { Authorization: `Bearer ${token}` };

  const [postRes, profRes] = await Promise.all([
    fetch(`${base}/posts/${id}`, { headers, cache: "no-store" }),
    fetch(`${base}/professional/me`, { headers, cache: "no-store" }),
  ]);

  if (!postRes.ok) notFound();

  const post = await postRes.json();
  const professional = profRes.ok ? await profRes.json() : null;

  const canAnswer =
    professional?.verification_status === "VERIFIED" &&
    professional?.subscription_tier !== "NONE" &&
    post.type === "QUESTION";

  return (
    <main className="mx-auto w-full max-w-2xl px-4 py-8">
      <PostDetail
        post={post}
        token={token}
        canAnswer={canAnswer}
        questionAuthorId={post.user_id}
      />
    </main>
  );
}
