"use client";

import { useState } from "react";

interface Report {
  id: string;
  post_id: string;
  reporter_id: string;
  reason: string;
  notes: string | null;
  post_content: string;
  post_type: string;
  created_at: string;
}

interface ReportsQueueProps {
  initialReports: Report[];
  token: string;
}

export function ReportsQueue({ initialReports, token }: ReportsQueueProps) {
  const [reports, setReports] = useState<Report[]>(initialReports);
  const [resolving, setResolving] = useState<string | null>(null);

  async function resolve(reportId: string, action: "DISMISSED" | "REMOVED") {
    setResolving(reportId);
    try {
      await fetch(`/api/capybaraz/admin/reports/${reportId}/resolve`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ action }),
      });
      setReports((prev) => prev.filter((r) => r.id !== reportId));
    } finally {
      setResolving(null);
    }
  }

  const REASON_LABELS: Record<string, string> = {
    SPAM: "Spam",
    MISINFORMATION: "Desinformação",
    OFFENSIVE: "Conteúdo ofensivo",
    OTHER: "Outro",
  };

  if (reports.length === 0) {
    return (
      <div className="rounded-2xl border border-zinc-100 bg-zinc-50 px-6 py-12 text-center text-sm text-zinc-400">
        Nenhuma denúncia pendente.
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-3">
      {reports.map((report) => (
        <div key={report.id} className="rounded-2xl border border-zinc-200 bg-white p-5">
          <div className="mb-3 flex items-start justify-between gap-3">
            <div>
              <span className="rounded-full bg-red-100 px-2 py-0.5 text-xs font-medium text-red-700">
                {REASON_LABELS[report.reason] ?? report.reason}
              </span>
              <p className="mt-2 text-sm text-zinc-700 line-clamp-3">{report.post_content}</p>
              {report.notes && (
                <p className="mt-1 text-xs text-zinc-400">Nota: {report.notes}</p>
              )}
              <p className="mt-1 text-xs text-zinc-400">
                {new Date(report.created_at).toLocaleDateString("pt-BR")}
              </p>
            </div>
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => resolve(report.id, "DISMISSED")}
              disabled={resolving === report.id}
              className="rounded-full border border-zinc-200 px-4 py-1.5 text-xs font-medium text-zinc-600 hover:bg-zinc-50 disabled:opacity-50"
            >
              Dispensar
            </button>
            <button
              onClick={() => resolve(report.id, "REMOVED")}
              disabled={resolving === report.id}
              className="rounded-full bg-red-600 px-4 py-1.5 text-xs font-medium text-white hover:bg-red-700 disabled:opacity-50"
            >
              Remover Post
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
