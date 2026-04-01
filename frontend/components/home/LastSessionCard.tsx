import type { JSX } from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";

import colors from "@/constants/colors";
import spacing from "@/constants/spacing";
import Typography from "@/constants/typography";

interface LastSessionCardProps {
  onPress: () => void;
}

export default function LastSessionCard({ onPress }: LastSessionCardProps): JSX.Element {
  return (
    <TouchableOpacity
      activeOpacity={0.86}
      onPress={onPress}
      style={styles.card}
      accessibilityRole="button"
    >
      <Text style={styles.label}>LAST SESSION</Text>
      <View style={styles.content}>
        <Text style={styles.title}>Push Day - 2 days ago</Text>
        <Text style={styles.detail}>6 exercises - 14 sets</Text>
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
    rowGap: spacing.sm,
    shadowColor: colors.primary,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.12,
    shadowRadius: 6,
    elevation: 2
  },
  label: {
    ...Typography.heading,
    color: colors.text
  },
  content: {
    rowGap: spacing.xs
  },
  title: {
    color: colors.text,
    ...Typography.subheading
  },
  detail: {
    color: colors.textMuted,
    ...Typography.body
  }
});
