import type { JSX } from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";

import colors from "@/constants/colors";
import spacing from "@/constants/spacing";
import Typography from "@/constants/typography";

interface WeeklyProgressCardProps {
  onPress: () => void;
}

export default function WeeklyProgressCard({ onPress }: WeeklyProgressCardProps): JSX.Element {
  return (
    <TouchableOpacity
      activeOpacity={0.86}
      onPress={onPress}
      style={styles.card}
      accessibilityRole="button"
    >
      <Text style={styles.label}>THIS WEEK</Text>
      <View style={styles.content}>
        <Text style={styles.primaryLine}>Mon {"\u{2705}"}   Wed {"\u{2705}"}   Fri -</Text>
        <Text style={styles.secondaryLine}>Streak: 8 days {"\u{1F525}"}</Text>
      </View>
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
  label: {
    ...Typography.heading,
    color: colors.text
  },
  content: {
    rowGap: spacing.xs
  },
  primaryLine: {
    color: colors.text,
    fontSize: 14,
    fontWeight: "700",
    letterSpacing: 0.4
  },
  secondaryLine: {
    color: colors.textMuted,
    ...Typography.body
  }
});
