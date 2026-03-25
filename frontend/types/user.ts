export type ExperienceLevel = "beginner" | "intermediate" | "advanced";
export type TrainingGoal = "strength" | "hypertrophy" | "maintenance";
export type UnitSystem = "kg" | "lbs";

export interface UserProfile {
  id: string;
  user_id: string;
  name: string | null;
  age: number | null;
  gender: string | null;
  height_cm: number | null;
  weight_kg: number | null;
  experience_level: ExperienceLevel | null;
  goal: TrainingGoal | null;
  days_per_week: number | null;
  unit_system: UnitSystem;
  created_at: string;
  updated_at: string;
}

export interface UserContextNote {
  id: string;
  user_id: string;
  note: string;
  source: "user_input" | "ai_detected" | null;
  created_at: string;
}

export interface OnboardingState {
  completed: boolean;
  completed_at?: string;
  suggested_template?: {
    id: string;
    name: string;
  } | null;
}
