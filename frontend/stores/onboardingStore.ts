import { create } from "zustand";

import type { ExperienceLevel, Goal, UnitSystem } from "@/types/onboarding";

interface OnboardingState {
  goal: Goal | null;
  experience_level: ExperienceLevel | null;
  days_per_week: number | null;
  unit_system: UnitSystem | null;
  setGoal: (goal: Goal) => void;
  setExperience: (experienceLevel: ExperienceLevel) => void;
  setDays: (daysPerWeek: number) => void;
  setUnit: (unitSystem: UnitSystem) => void;
  reset: () => void;
}

const useOnboardingStore = create<OnboardingState>((set) => ({
  goal: null,
  experience_level: null,
  days_per_week: null,
  unit_system: null,
  setGoal: (goal: Goal): void => {
    set({ goal });
  },
  setExperience: (experienceLevel: ExperienceLevel): void => {
    set({ experience_level: experienceLevel });
  },
  setDays: (daysPerWeek: number): void => {
    set({ days_per_week: daysPerWeek });
  },
  setUnit: (unitSystem: UnitSystem): void => {
    set({ unit_system: unitSystem });
  },
  reset: (): void => {
    set({
      goal: null,
      experience_level: null,
      days_per_week: null,
      unit_system: null
    });
  }
}));

export default useOnboardingStore;
