import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { InfiniteFeed } from "@/src/features/feed/components/InfiniteFeed";

export default async function FeedPage() {
  const cookieStore = await cookies();
  const token = cookieStore.get("auth_token")?.value;

  if (!token) {
    redirect("/pt/login");
  }

  return (
    <main className="mx-auto w-full max-w-2xl px-4 py-8">
      <InfiniteFeed token={token} />
    </main>
  );
}
