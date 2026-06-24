"use client";

import { useState } from "react";

export function useMarkLeadContacted(token: string) {
  const [loading, setLoading] = useState(false);

  async function markContacted(leadId: string) {
    setLoading(true);
    try {
      await fetch(`/api/capybaraz/leads/${leadId}`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ status: "CONTACTED" }),
      });
    } finally {
      setLoading(false);
    }
  }

  return { markContacted, loading };
}
