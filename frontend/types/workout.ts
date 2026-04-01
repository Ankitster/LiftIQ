import { StimulusRating, WorkoutStatus } from "@/constants/enums";

export interface WorkoutSession {
  id: string;
  user_id: string;
  name: string | null;
  started_at: string | null;
  ended_at: string | null;
  status: WorkoutStatus;
  stimulus_rating: StimulusRating | null;
  is_deload: boolean;
  total_volume: number | null;
  total_sets: number | null;
  ai_narrative: string | null;
  created_at: string;
  updated_at: string;
  client_updated_at: string | null;
  is_synced: boolean;
}

export interface WorkoutExercise {
  id: string;
  session_id: string;
  exercise_id: string;
  order_index: number;
  is_substituted: boolean;
  original_exercise_id: string | null;
  created_at: string;
  client_updated_at: string | null;
}

export interface WorkoutSet {
  id: string;
  client_set_id: string;
  workout_exercise_id: string;
  set_number: number;
  weight: number | null;
  reps: number | null;
  is_failure: boolean;
  is_warmup: boolean;
  rpe: number | null;
  notes: string | null;
  created_at: string;
  client_updated_at: string | null;
  is_synced: boolean;
}

export interface NextSuggestion {
  weight: number | null;
  reps: number | null;
  rationale: string;
}

export interface PRDetected {
  type: "estimated_1rm" | "rep_pr" | "volume";
  value: number;
  previous_value: number;
  delta_percent: number;
}

export interface LogSetResponse {
  set: {
    id: string;
    client_set_id: string;
    set_number: number;
    weight: number | null;
    reps: number | null;
    is_failure: boolean;
    is_warmup: boolean;
    rpe: number | null;
  };
  next_suggestion: NextSuggestion | null;
  pr_detected: PRDetected | null;
}

export interface ActiveWorkout {
  session_id: string;
  name: string;
  started_at: string;
  status: string;
  exercise_count: number;
  set_count: number;
  elapsed_minutes: number;
}
