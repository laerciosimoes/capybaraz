"use client";

interface LeadQuotaBannerProps {
  used: number;
  limit: number | null;
}

export function LeadQuotaBanner({ used, limit }: LeadQuotaBannerProps) {
  if (limit === null) {
    return (
      <div className="rounded-xl bg-green-50 border border-green-200 px-4 py-3 text-sm text-green-800">
        <span className="font-semibold">Leads este ciclo: {used}</span>
        <span className="ml-2 text-green-600">Ilimitado (plano Clínica)</span>
      </div>
    );
  }

  const pct = Math.min(100, Math.round((used / limit) * 100));
  const isNearLimit = pct >= 80;

  return (
    <div className={`rounded-xl border px-4 py-3 text-sm ${isNearLimit ? "bg-amber-50 border-amber-200" : "bg-zinc-50 border-zinc-200"}`}>
      <div className="flex items-center justify-between mb-2">
        <span className="font-semibold text-zinc-800">Leads este ciclo</span>
        <span className={`font-medium ${isNearLimit ? "text-amber-700" : "text-zinc-600"}`}>
          {used} / {limit}
        </span>
      </div>
      <div className="h-2 rounded-full bg-zinc-200">
        <div
          className={`h-2 rounded-full transition-all ${isNearLimit ? "bg-amber-500" : "bg-[#4E68B7]"}`}
          style={{ width: `${pct}%` }}
        />
      </div>
      {isNearLimit && (
        <p className="mt-2 text-xs text-amber-700">
          Você está próximo do limite. Considere fazer upgrade para o plano PRO.
        </p>
      )}
    </div>
  );
}
