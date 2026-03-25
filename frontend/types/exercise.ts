import {
  ExerciseCategory,
  FatigueProfile,
  MovementPattern,
  MuscleGroup,
  ProgressionSpeed,
  ProgressionType
} from "@/constants/enums";

export interface Exercise {
  id: string;
  name: string;
  canonical_name: string;
  primary_muscle: MuscleGroup | null;
  secondary_muscles: MuscleGroup[] | null;
  category: ExerciseCategory | null;
  movement_pattern: MovementPattern | null;
  typical_rep_min: number | null;
  typical_rep_max: number | null;
  progression_type: ProgressionType | null;
  weight_increment: number | null;
  fatigue_profile: FatigueProfile | null;
  progression_speed: ProgressionSpeed | null;
  equipment: string[] | null;
  created_at: string;
}

export interface ExerciseFormCue {
  id: string;
  exercise_id: string;
  type: "cue" | "mistake";
  content: string;
  order_index: number;
}

export interface ExerciseSubstitution {
  id: string;
  exercise_id: string;
  substitute_exercise_id: string;
  priority: number;
  canonical_name?: string;
}

export interface LastPerformanceSet {
  set_number: number;
  weight: number | null;
  reps: number | null;
  rpe: number | null;
}

export interface LastPerformance {
  exercise_id: string;
  session_name: string;
  session_date: string;
  sets: LastPerformanceSet[];
}
