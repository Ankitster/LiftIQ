import { useMutation, type UseMutationResult } from "@tanstack/react-query";
import { useRouter } from "expo-router";

import { apiPost } from "@/lib/api";
import type { OnboardingCompleteResponse, OnboardingPayload } from "@/types/onboarding";

async function submitOnboarding(payload: OnboardingPayload): Promise<OnboardingCompleteResponse> {
  const requestBody: Record<string, string | number> = {
    goal: payload.goal,
    experience_level: payload.experience_level,
    days_per_week: payload.days_per_week,
    unit_system: payload.unit_system
  };

  return apiPost<OnboardingCompleteResponse, Record<string, string | number>>(
    "/onboarding/complete",
    requestBody
  );
}

export function useOnboarding(): UseMutationResult<
  OnboardingCompleteResponse,
  Error,
  OnboardingPayload
> {
  const router = useRouter();

  return useMutation({
    mutationFn: submitOnboarding,
    onSuccess: (data: OnboardingCompleteResponse): void => {
      if (data.suggested_template) {
        console.log(
          `[Onboarding] Suggested template: ${data.suggested_template.name} (${data.suggested_template.id})`
        );
      }

      router.replace("/");
    }
  });
}

export default useOnboarding;
