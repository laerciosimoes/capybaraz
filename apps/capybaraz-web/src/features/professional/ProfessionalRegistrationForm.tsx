"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

const CREDENTIAL_BODIES = ["CRM", "CRN", "CREF", "CRO", "CRP", "COREN", "CRF", "CFBM", "OTHER"];
const BR_STATES = ["AC","AL","AP","AM","BA","CE","DF","ES","GO","MA","MT","MS","MG","PA","PB","PR","PE","PI","RJ","RN","RS","RO","RR","SC","SP","SE","TO"];

interface RegistrationFormState {
  specialties: string;
  credentialNumber: string;
  credentialBody: string;
  credentialState: string;
  website: string;
  linkedin: string;
  error: string | null;
  loading: boolean;
}

interface ProfessionalRegistrationFormProps {
  token: string;
}

export function ProfessionalRegistrationForm({ token }: ProfessionalRegistrationFormProps) {
  const router = useRouter();
  const [state, setState] = useState<RegistrationFormState>({
    specialties: "",
    credentialNumber: "",
    credentialBody: "CRM",
    credentialState: "SP",
    website: "",
    linkedin: "",
    error: null,
    loading: false,
  });

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setState((s) => ({ ...s, loading: true, error: null }));

    const specialties = state.specialties.split(",").map((s) => s.trim()).filter(Boolean);
    if (!specialties.length) {
      setState((s) => ({ ...s, loading: false, error: "Informe ao menos uma especialidade." }));
      return;
    }

    const res = await fetch("/api/capybaraz/professionals/register", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({
        specialties,
        credential_number: state.credentialNumber,
        credential_body: state.credentialBody,
        credential_state: state.credentialState,
        website: state.website || null,
        linkedin: state.linkedin || null,
      }),
    });

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      setState((s) => ({ ...s, loading: false, error: data.detail ?? "Erro ao registrar." }));
      return;
    }

    router.push("/pt/profissionais/assinar");
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5 rounded-2xl border border-zinc-200 bg-white p-6">
      <h2 className="font-['Aldrich'] text-xl font-bold text-blue-950">Registro de Profissional</h2>

      {state.error && (
        <p className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{state.error}</p>
      )}

      <label className="flex flex-col gap-1">
        <span className="text-sm font-medium text-zinc-700">Especialidades (separadas por vírgula)</span>
        <input
          type="text"
          required
          value={state.specialties}
          onChange={(e) => setState((s) => ({ ...s, specialties: e.target.value }))}
          placeholder="Ex: Cardiologia, Medicina do Esporte"
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7]"
        />
      </label>

      <div className="flex gap-3">
        <label className="flex flex-1 flex-col gap-1">
          <span className="text-sm font-medium text-zinc-700">Conselho</span>
          <select
            value={state.credentialBody}
            onChange={(e) => setState((s) => ({ ...s, credentialBody: e.target.value }))}
            className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7]"
          >
            {CREDENTIAL_BODIES.map((b) => <option key={b}>{b}</option>)}
          </select>
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-sm font-medium text-zinc-700">Número</span>
          <input
            type="text"
            required
            value={state.credentialNumber}
            onChange={(e) => setState((s) => ({ ...s, credentialNumber: e.target.value }))}
            className="w-32 rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7]"
          />
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-sm font-medium text-zinc-700">UF</span>
          <select
            value={state.credentialState}
            onChange={(e) => setState((s) => ({ ...s, credentialState: e.target.value }))}
            className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7]"
          >
            {BR_STATES.map((uf) => <option key={uf}>{uf}</option>)}
          </select>
        </label>
      </div>

      <label className="flex flex-col gap-1">
        <span className="text-sm font-medium text-zinc-700">Site (opcional)</span>
        <input
          type="url"
          value={state.website}
          onChange={(e) => setState((s) => ({ ...s, website: e.target.value }))}
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7]"
        />
      </label>

      <label className="flex flex-col gap-1">
        <span className="text-sm font-medium text-zinc-700">LinkedIn (opcional)</span>
        <input
          type="url"
          value={state.linkedin}
          onChange={(e) => setState((s) => ({ ...s, linkedin: e.target.value }))}
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-[#4E68B7]"
        />
      </label>

      <button
        type="submit"
        disabled={state.loading}
        className="rounded-full bg-[#4E68B7] px-6 py-2.5 text-sm font-semibold text-white disabled:opacity-50"
      >
        {state.loading ? "Enviando..." : "Enviar para análise"}
      </button>
    </form>
  );
}
