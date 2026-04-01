import { useQuery, type UseQueryResult } from "@tanstack/react-query";

import { ApiError, apiGet } from "@/lib/api";
import type { ActiveWorkout } from "@/types/workout";

async function fetchActiveWorkout(): Promise<ActiveWorkout | null> {
  try {
    const activeWorkout = await apiGet<ActiveWorkout | null>("/workouts/active");
    return activeWorkout ?? null;
  } catch (error: unknown) {
    if (error instanceof ApiError && error.status === 404) {
      return null;
    }

    if (error instanceof Error) {
      throw error;
    }

    throw new Error("Failed to fetch active workout.");
  }
}

export default function useActiveWorkout(): UseQueryResult<ActiveWorkout | null, Error> {
  return useQuery<ActiveWorkout | null, Error>({
    queryKey: ["workouts", "active"],
    queryFn: fetchActiveWorkout,
    staleTime: 15_000
  });
}
