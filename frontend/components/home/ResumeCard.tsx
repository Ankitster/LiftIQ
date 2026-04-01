import type { JSX } from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";

import colors from "@/constants/colors";
import spacing from "@/constants/spacing";
import Typography from "@/constants/typography";
import type { ActiveWorkout } from "@/types/workout";

interface ResumeCardProps {
  workout: ActiveWorkout | null;
  onPress: () => void;
}

export default function ResumeCard({ workout, onPress }: ResumeCardProps): JSX.Element | null {
  if (!workout) {
    return null;
  }

  const title = `Resume - ${workout.name} - ${workout.elapsed_minutes} min`;
  const detail = `${workout.exercise_count} exercises - ${workout.set_count} sets`;

  return (
    <TouchableOpacity
      activeOpacity={0.85}
      style={styles.card}
      onPress={onPress}
      accessibilityRole="button"
    >
      <View style={styles.badge}>
        <Text style={styles.badgeText}>RESUME WORKOUT</Text>
      </View>
      <Text style={styles.title}>{title}</Text>
      <Text style={styles.detail}>{detail}</Text>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.surface,
    borderRadius: 12,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.md,
    borderWidth: 1,
    borderColor: colors.border,
    rowGap: spacing.sm
  },
  badge: {
    alignSelf: "flex-start",
    backgroundColor: colors.successTint,
    borderWidth: 1,
    borderColor: colors.primary,
    borderRadius: 999,
    paddingHorizontal: spacing.sm,
    paddingVertical: spacing.xs
  },
  badgeText: {
    color: colors.primary,
    fontSize: 11,
    fontWeight: "700",
    letterSpacing: 0.9
  },
  title: {
    ...Typography.subheading,
    color: colors.text
  },
  detail: {
    color: colors.textMuted,
    ...Typography.body
  }
});
