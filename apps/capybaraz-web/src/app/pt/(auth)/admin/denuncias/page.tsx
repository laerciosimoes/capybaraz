import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { ReportsQueue } from "@/src/features/admin/components/ReportsQueue";

export default async function DenunciasPage() {
  const cookieStore = await cookies();
  const token = cookieStore.get("auth_token")?.value;

  if (!token) redirect("/pt/login");

  const base = process.env.INTERNAL_API_URL ?? "http://capybaraz-community:8011";
  const res = await fetch(`${base}/admin/reports`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });

  if (res.status === 403) redirect("/pt/feed");

  const reports = res.ok ? await res.json() : [];

  return (
    <main className="mx-auto w-full max-w-2xl px-4 py-8">
      <h1 className="mb-6 font-aldrich text-2xl font-bold text-[#172554]">
        Denúncias Pendentes
      </h1>
      <ReportsQueue initialReports={reports} token={token} />
    </main>
  );
}
