export type Goal = "strength" | "hypertrophy" | "general_fitness";

export type ExperienceLevel = "beginner" | "intermediate" | "advanced";

export type UnitSystem = "kg" | "lbs";

export interface OnboardingPayload {
  goal: Goal;
  experience_level: ExperienceLevel;
  days_per_week: number;
  unit_system: UnitSystem;
}

export interface SuggestedTemplate {
  id: string;
  name: string;
}

export interface OnboardingCompleteResponse {
  completed: boolean;
  completed_at: string;
  suggested_template: SuggestedTemplate | null;
}
