"use client";

import { useState } from "react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";

interface RegisterFormState {
  email: string;
  password: string;
  confirmPassword: string;
  error: string | null;
  loading: boolean;
}

export function RegisterForm() {
  const t = useTranslations();
  const router = useRouter();
  const [state, setState] = useState<RegisterFormState>({
    email: "",
    password: "",
    confirmPassword: "",
    error: null,
    loading: false,
  });

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (state.password !== state.confirmPassword) {
      setState((s) => ({ ...s, error: "As senhas não coincidem." }));
      return;
    }

    setState((s) => ({ ...s, loading: true, error: null }));

    const res = await fetch("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: state.email, password: state.password }),
    });

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      setState((s) => ({ ...s, loading: false, error: data.detail ?? t("errors.generic") }));
      return;
    }

    router.push("/pt/feed");
  }

  return (
    <form onSubmit={handleSubmit} className="flex w-full max-w-sm flex-col gap-4">
      <h1 className="font-['Aldrich'] text-2xl font-bold text-blue-950">{t("auth.registerTitle")}</h1>

      {state.error && (
        <p className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{state.error}</p>
      )}

      <label className="flex flex-col gap-1">
        <span className="text-sm font-medium text-zinc-700">{t("auth.email")}</span>
        <input
          type="email"
          required
          value={state.email}
          onChange={(e) => setState((s) => ({ ...s, email: e.target.value }))}
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7] focus:ring-1 focus:ring-[#4E68B7]"
        />
      </label>

      <label className="flex flex-col gap-1">
        <span className="text-sm font-medium text-zinc-700">{t("auth.password")}</span>
        <input
          type="password"
          required
          minLength={8}
          value={state.password}
          onChange={(e) => setState((s) => ({ ...s, password: e.target.value }))}
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7] focus:ring-1 focus:ring-[#4E68B7]"
        />
      </label>

      <label className="flex flex-col gap-1">
        <span className="text-sm font-medium text-zinc-700">{t("auth.confirmPassword")}</span>
        <input
          type="password"
          required
          minLength={8}
          value={state.confirmPassword}
          onChange={(e) => setState((s) => ({ ...s, confirmPassword: e.target.value }))}
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7] focus:ring-1 focus:ring-[#4E68B7]"
        />
      </label>

      <button
        type="submit"
        disabled={state.loading}
        className="rounded-full bg-[#4E68B7] px-6 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#4E68B7]/80 disabled:opacity-50"
      >
        {state.loading ? "..." : t("auth.register")}
      </button>

      <Link href="/pt/login" className="text-center text-sm text-[#4E68B7] hover:underline">
        {t("auth.alreadyHaveAccount")}
      </Link>
    </form>
  );
}
