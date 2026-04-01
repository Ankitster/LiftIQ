import type { JSX } from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";

import colors from "@/constants/colors";
import spacing from "@/constants/spacing";
import Typography from "@/constants/typography";

export default function DeloadBanner(): JSX.Element {
  return (
    <View style={styles.banner}>
      <Text style={styles.title}>Deload suggestion</Text>
      <Text style={styles.body}>
        Your recent sessions show reduced performance. Consider a lighter week to recover.
      </Text>
      <TouchableOpacity
        activeOpacity={0.84}
        onPress={(): void => {
          console.log("[Home] Deload banner dismissed.");
        }}
        style={styles.dismissButton}
        accessibilityRole="button"
      >
        <Text style={styles.dismissText}>Dismiss</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  banner: {
    borderLeftWidth: 3,
    borderLeftColor: colors.warning,
    backgroundColor: colors.surfaceElevated,
    borderRadius: 10,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.md,
    rowGap: spacing.sm
  },
  title: {
    color: colors.text,
    ...Typography.subheading
  },
  body: {
    color: colors.textMuted,
    ...Typography.body,
    lineHeight: 18
  },
  dismissButton: {
    alignSelf: "flex-start",
    backgroundColor: colors.surface,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 8,
    paddingHorizontal: spacing.sm,
    paddingVertical: spacing.xs
  },
  dismissText: {
    color: colors.text,
    ...Typography.body
  }
});
