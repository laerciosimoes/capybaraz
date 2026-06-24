import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { LGPDPage } from "@/src/features/lgpd/LGPDPage";

export default async function LGPDRoute() {
  const cookieStore = await cookies();
  const token = cookieStore.get("auth_token")?.value;

  if (!token) {
    redirect("/pt/login");
  }

  return <LGPDPage token={token} />;
}
