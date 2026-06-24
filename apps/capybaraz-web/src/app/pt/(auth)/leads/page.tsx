import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { LeadDashboard } from "@/src/features/professional/components/LeadDashboard";

export default async function LeadsPage() {
  const cookieStore = await cookies();
  const token = cookieStore.get("auth_token")?.value;

  if (!token) redirect("/pt/login");

  const base = process.env.INTERNAL_API_URL ?? "http://capybaraz-community:8011";
  const res = await fetch(`${base}/leads`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });

  if (res.status === 403) redirect("/pt/feed");
  if (!res.ok) {
    return (
      <main className="mx-auto w-full max-w-2xl px-4 py-8">
        <p className="text-sm text-zinc-400">Erro ao carregar leads.</p>
      </main>
    );
  }

  const data = await res.json();

  return (
    <main className="mx-auto w-full max-w-2xl px-4 py-8">
      <h1 className="mb-6 font-aldrich text-2xl font-bold text-[#172554]">Meus Leads</h1>
      <LeadDashboard
        initialLeads={data.leads}
        usedThisCycle={data.used_this_cycle}
        cycleLimit={data.cycle_limit}
        token={token}
      />
    </main>
  );
}
