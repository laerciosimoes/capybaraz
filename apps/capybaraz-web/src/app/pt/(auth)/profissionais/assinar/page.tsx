import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { SubscriptionPlans } from "@/src/features/professional/SubscriptionPlans";

export default async function SubscriptionPage() {
  const cookieStore = await cookies();
  const token = cookieStore.get("auth_token")?.value;
  if (!token) redirect("/pt/login");

  return (
    <main className="mx-auto w-full max-w-3xl px-4 py-12">
      <h1 className="mb-2 text-center font-['Aldrich'] text-2xl font-bold text-blue-950">Escolha seu plano</h1>
      <p className="mb-10 text-center text-zinc-500">
        Assine um plano profissional para responder perguntas e receber leads de pacientes.
      </p>
      <SubscriptionPlans token={token} />
    </main>
  );
}
