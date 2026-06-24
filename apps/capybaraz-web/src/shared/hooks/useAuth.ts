"use client";

import { useEffect, useState } from "react";

interface AuthState {
  userId: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}

export function useAuth(): AuthState {
  const [state, setState] = useState<AuthState>({
    userId: null,
    isAuthenticated: false,
    isLoading: true,
  });

  useEffect(() => {
    fetch("/api/auth/me")
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        setState({
          userId: data?.user_id ?? null,
          isAuthenticated: !!data?.user_id,
          isLoading: false,
        });
      })
      .catch(() => setState({ userId: null, isAuthenticated: false, isLoading: false }));
  }, []);

  return state;
}
