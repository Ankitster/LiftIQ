import type { JSX } from "react";
import { useMemo } from "react";
import {
  Alert,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View
} from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import SelectionCard from "@/components/shared/SelectionCard";
import colors from "@/constants/colors";
import spacing from "@/constants/spacing";
import useOnboarding from "@/hooks/useOnboarding";
import useOnboardingStore from "@/stores/onboardingStore";
import type { ExperienceLevel, Goal, OnboardingPayload, UnitSystem } from "@/types/onboarding";

interface Option<TValue> {
  label: string;
  value: TValue;
}

const GOAL_OPTIONS: ReadonlyArray<Option<Goal>> = [
  { label: "Strength", value: "strength" },
  { label: "Hypertrophy", value: "hypertrophy" },
  { label: "General Fitness", value: "general_fitness" }
];

const EXPERIENCE_OPTIONS: ReadonlyArray<Option<ExperienceLevel>> = [
  { label: "Beginner", value: "beginner" },
  { label: "Intermediate", value: "intermediate" },
  { label: "Advanced", value: "advanced" }
];

const DAYS_OPTIONS: ReadonlyArray<Option<number>> = [
  { label: "2", value: 2 },
  { label: "3", value: 3 },
  { label: "4", value: 4 },
  { label: "5+", value: 5 }
];

const UNIT_OPTIONS: ReadonlyArray<Option<UnitSystem>> = [
  { label: "kg", value: "kg" },
  { label: "lbs", value: "lbs" }
];

export default function OnboardingScreen(): JSX.Element {
  const insets = useSafeAreaInsets();
  const styles = useMemo(() => createStyles(insets.bottom), [insets.bottom]);

  const goal = useOnboardingStore((state) => state.goal);
  const experienceLevel = useOnboardingStore((state) => state.experience_level);
  const daysPerWeek = useOnboardingStore((state) => state.days_per_week);
  const unitSystem = useOnboardingStore((state) => state.unit_system);

  const setGoal = useOnboardingStore((state) => state.setGoal);
  const setExperience = useOnboardingStore((state) => state.setExperience);
  const setDays = useOnboardingStore((state) => state.setDays);
  const setUnit = useOnboardingStore((state) => state.setUnit);
  const reset = useOnboardingStore((state) => state.reset);

  const onboardingMutation = useOnboarding();

  const isComplete =
    goal !== null &&
    experienceLevel !== null &&
    daysPerWeek !== null &&
    unitSystem !== null;

  const isContinueDisabled = !isComplete || onboardingMutation.isPending;

  const handleContinue = (): void => {
    if (!goal || !experienceLevel || !daysPerWeek || !unitSystem) {
      return;
    }

    const payload: OnboardingPayload = {
      goal,
      experience_level: experienceLevel,
      days_per_week: daysPerWeek,
      unit_system: unitSystem
    };

    onboardingMutation.mutate(payload, {
      onSuccess: (): void => {
        reset();
      },
      onError: (error: Error): void => {
        Alert.alert("Unable to continue", error.message);
      }
    });
  };

  return (
    <View style={styles.container}>
      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <Text style={styles.heading}>LiftIQ</Text>

        <View style={styles.sections}>
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Goal</Text>
            <View style={styles.optionsGrid}>
              {GOAL_OPTIONS.map((option) => (
                <View key={option.value} style={styles.optionItem}>
                  <SelectionCard
                    label={option.label}
                    selected={goal === option.value}
                    onPress={(): void => {
                      setGoal(option.value);
                    }}
                  />
                </View>
              ))}
            </View>
          </View>

          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Experience</Text>
            <View style={styles.optionsGrid}>
              {EXPERIENCE_OPTIONS.map((option) => (
                <View key={option.value} style={styles.optionItem}>
                  <SelectionCard
                    label={option.label}
                    selected={experienceLevel === option.value}
                    onPress={(): void => {
                      setExperience(option.value);
                    }}
                  />
                </View>
              ))}
            </View>
          </View>

          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Days per week</Text>
            <View style={styles.optionsGrid}>
              {DAYS_OPTIONS.map((option) => (
                <View key={option.label} style={styles.optionItem}>
                  <SelectionCard
                    label={option.label}
                    selected={daysPerWeek === option.value}
                    onPress={(): void => {
                      setDays(option.value);
                    }}
                  />
                </View>
              ))}
            </View>
          </View>

          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Units</Text>
            <View style={styles.optionsGrid}>
              {UNIT_OPTIONS.map((option) => (
                <View key={option.value} style={styles.optionItem}>
                  <SelectionCard
                    label={option.label}
                    selected={unitSystem === option.value}
                    onPress={(): void => {
                      setUnit(option.value);
                    }}
                  />
                </View>
              ))}
            </View>
          </View>
        </View>
      </ScrollView>

      <View style={styles.footer}>
        <TouchableOpacity
          activeOpacity={0.85}
          onPress={handleContinue}
          disabled={isContinueDisabled}
          style={[styles.continueButton, isContinueDisabled && styles.continueButtonDisabled]}
        >
          <Text style={[styles.continueText, isContinueDisabled && styles.continueTextDisabled]}>
            {onboardingMutation.isPending ? "Saving..." : "Continue"}
          </Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

function createStyles(bottomInset: number) {
  return StyleSheet.create({
    container: {
      flex: 1,
      backgroundColor: colors.background
    },
    content: {
      paddingHorizontal: spacing.md,
      paddingTop: spacing.md,
      paddingBottom: 120
    },
    heading: {
      color: colors.text,
      fontSize: 24,
      fontWeight: "700",
      marginBottom: spacing.lg
    },
    sections: {
      rowGap: spacing.lg
    },
    section: {
      rowGap: spacing.sm
    },
    sectionTitle: {
      color: colors.text,
      fontSize: 20,
      fontWeight: "700"
    },
    optionsGrid: {
      flexDirection: "row",
      flexWrap: "wrap",
      columnGap: spacing.sm,
      rowGap: spacing.sm
    },
    optionItem: {
      flexBasis: "48%"
    },
    footer: {
      borderTopWidth: 1,
      borderTopColor: colors.border,
      backgroundColor: colors.background,
      paddingHorizontal: spacing.md,
      paddingTop: spacing.sm,
      paddingBottom: bottomInset + spacing.md
    },
    continueButton: {
      height: 52,
      borderRadius: 10,
      backgroundColor: colors.primary,
      alignItems: "center",
      justifyContent: "center"
    },
    continueButtonDisabled: {
      backgroundColor: colors.border
    },
    continueText: {
      color: colors.background,
      fontSize: 16,
      fontWeight: "700"
    },
    continueTextDisabled: {
      color: colors.textMuted
    }
  });
}
