import type { Session, User } from "@supabase/supabase-js";
import { create } from "zustand";

import { supabase } from "@/lib/supabase";

interface AuthStoreState {
  session: Session | null;
  user: User | null;
  isLoading: boolean;
  setSession: (session: Session | null) => void;
  signOut: () => Promise<void>;
  initialize: () => Promise<void>;
}

let hasSubscribed = false;

export const useAuthStore = create<AuthStoreState>((set, get) => ({
  session: null,
  user: null,
  isLoading: true,

  setSession: (session: Session | null): void => {
    set({
      session,
      user: session?.user ?? null
    });
  },

  initialize: async (): Promise<void> => {
    set({ isLoading: true });

    if (!supabase) {
      get().setSession(null);
      set({ isLoading: false });
      return;
    }

    if (!hasSubscribed) {
      supabase.auth.onAuthStateChange((_event, nextSession) => {
        get().setSession(nextSession);
      });
      hasSubscribed = true;
    }

    try {
      const {
        data: { session },
        error
      } = await supabase.auth.getSession();

      if (error) {
        console.warn(`[Auth] Failed to restore session: ${error.message}`);
        get().setSession(null);
      } else {
        get().setSession(session);
      }
    } catch (_error: unknown) {
      get().setSession(null);
    } finally {
      set({ isLoading: false });
    }
  },

  signOut: async (): Promise<void> => {
    set({ isLoading: true });

    try {
      if (supabase) {
        const { error } = await supabase.auth.signOut();
        if (error) {
          console.warn(`[Auth] Failed to sign out: ${error.message}`);
        }
      }
    } catch (_error: unknown) {
      console.warn("[Auth] Sign out failed unexpectedly.");
    } finally {
      get().setSession(null);
      set({ isLoading: false });
    }
  }
}));

export default useAuthStore;
