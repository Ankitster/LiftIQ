import { useQuery, type UseQueryResult } from "@tanstack/react-query";

import { ApiError, apiGet } from "@/lib/api";
import type { Profile } from "@/types/profile";

async function fetchProfile(): Promise<Profile | null> {
  try {
    return await apiGet<Profile>("/profile");
  } catch (error: unknown) {
    if (error instanceof ApiError && error.status === 404) {
      return null;
    }

    if (error instanceof Error) {
      throw error;
    }

    throw new Error("Failed to fetch profile.");
  }
}

export default function useProfile(): UseQueryResult<Profile | null, Error> {
  return useQuery<Profile | null, Error>({
    queryKey: ["profile"],
    queryFn: fetchProfile,
    staleTime: 60_000
  });
}
