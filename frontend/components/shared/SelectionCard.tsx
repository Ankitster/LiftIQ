import type { JSX } from "react";
import { StyleSheet, Text, TouchableOpacity } from "react-native";

import colors from "@/constants/colors";
import spacing from "@/constants/spacing";

interface SelectionCardProps {
  label: string;
  selected: boolean;
  onPress: () => void;
}

export default function SelectionCard({
  label,
  selected,
  onPress
}: SelectionCardProps): JSX.Element {
  return (
    <TouchableOpacity
      activeOpacity={0.8}
      onPress={onPress}
      style={[styles.card, selected ? styles.cardSelected : styles.cardDefault]}
      accessibilityRole="button"
      accessibilityState={{ selected }}
    >
      <Text style={styles.label}>{label}</Text>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {
    minHeight: 56,
    borderRadius: 10,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.sm
  },
  cardDefault: {
    backgroundColor: colors.surfaceElevated,
    borderWidth: 1,
    borderColor: colors.border
  },
  cardSelected: {
    backgroundColor: colors.successTint,
    borderWidth: 2,
    borderColor: colors.primary
  },
  label: {
    color: colors.text,
    fontSize: 16,
    fontWeight: "700",
    textAlign: "center"
  }
});
