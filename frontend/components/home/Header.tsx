import type { JSX } from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useRouter } from "expo-router";

import colors from "@/constants/colors";
import spacing from "@/constants/spacing";
import Typography from "@/constants/typography";

export default function Header(): JSX.Element {
  const router = useRouter();

  return (
    <View style={styles.container}>
      <View style={styles.avatarPlaceholder} />

      <TouchableOpacity
        activeOpacity={0.82}
        onPress={(): void => {
          router.replace("/");
        }}
        style={styles.brandButton}
        accessibilityRole="button"
      >
        <Text style={styles.brandText}>LIFTIQ</Text>
      </TouchableOpacity>

      <View style={styles.actions}>
        <TouchableOpacity
          activeOpacity={0.82}
          onPress={(): void => {
            console.log("[Header] Search pressed.");
          }}
          style={styles.iconButton}
          accessibilityRole="button"
        >
          <Text style={styles.iconText}>{"\u{1F50D}"}</Text>
        </TouchableOpacity>

        <TouchableOpacity
          activeOpacity={0.82}
          onPress={(): void => {
            console.log("[Header] Settings pressed.");
          }}
          style={styles.iconButton}
          accessibilityRole="button"
        >
          <Text style={styles.iconText}>{"\u{2699}\u{FE0F}"}</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    height: 56,
    backgroundColor: colors.background,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
    paddingHorizontal: spacing.md,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between"
  },
  avatarPlaceholder: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: colors.surfaceElevated,
    borderWidth: 1,
    borderColor: colors.border
  },
  brandButton: {
    paddingHorizontal: spacing.sm,
    paddingVertical: spacing.xs
  },
  brandText: {
    ...Typography.brand,
    color: colors.text
  },
  actions: {
    width: 88,
    flexDirection: "row",
    justifyContent: "flex-end",
    columnGap: spacing.xs
  },
  iconButton: {
    width: 40,
    height: 40,
    borderRadius: 10,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: colors.surface
  },
  iconText: {
    fontSize: 17,
    color: colors.text
  }
});
