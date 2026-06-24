import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { AdminPendingList } from "@/src/features/professional/AdminPendingList";

export default async function PendingProfessionalsPage() {
  const cookieStore = await cookies();
  const token = cookieStore.get("auth_token")?.value;
  if (!token) redirect("/pt/login");

  return (
    <main className="mx-auto w-full max-w-3xl px-4 py-8">
      <h1 className="mb-6 font-['Aldrich'] text-2xl font-bold text-blue-950">Profissionais Pendentes</h1>
      <AdminPendingList token={token} />
    </main>
  );
}
