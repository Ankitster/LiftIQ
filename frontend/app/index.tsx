import type { JSX } from "react";
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useRouter } from "expo-router";
import { SafeAreaView } from "react-native-safe-area-context";

import DeloadBanner from "@/components/home/DeloadBanner";
import Header from "@/components/home/Header";
import LastSessionCard from "@/components/home/LastSessionCard";
import ResumeCard from "@/components/home/ResumeCard";
import WeeklyProgressCard from "@/components/home/WeeklyProgressCard";
import colors from "@/constants/colors";
import spacing from "@/constants/spacing";
import Typography from "@/constants/typography";
import useActiveWorkout from "@/hooks/useActiveWorkout";
import useProfile from "@/hooks/useProfile";

function getTimeGreetingLabel(): string {
  const hour = new Date().getHours();

  if (hour < 12) {
    return "Good morning";
  }
  if (hour < 17) {
    return "Good afternoon";
  }
  return "Good evening";
}

export default function HomeScreen(): JSX.Element {
  const router = useRouter();
  const profileQuery = useProfile();
  const activeWorkoutQuery = useActiveWorkout();

  const rawName = profileQuery.data?.name ?? "";
  const profileName = rawName.trim().length > 0 ? rawName.trim() : "Athlete";
  const greeting = `${getTimeGreetingLabel()}, ${profileName} \u{1F44B}`;

  const isLoading = profileQuery.isLoading || activeWorkoutQuery.isLoading;
  const hasError = profileQuery.isError || activeWorkoutQuery.isError;

  const handleStartWorkout = (): void => {
    console.log("[Home] Start workout pressed.");
    router.push("/workout");
  };

  const handleQuickStart = (): void => {
    console.log("[Home] Quick start pressed.");
  };

  const handleResumeWorkout = (): void => {
    const sessionId = activeWorkoutQuery.data?.session_id;
    if (sessionId) {
      console.log(`[Home] Resume workout pressed: ${sessionId}`);
    }
    router.push("/workout/active");
  };

  const handleOpenHistory = (): void => {
    router.push("/progress/history");
  };

  const handleOpenCharts = (): void => {
    router.push("/progress/charts");
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <Header />

      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.section}>
          <Text style={styles.greeting}>{greeting}</Text>
          {isLoading ? <Text style={styles.stateText}>Loading training data...</Text> : null}
          {hasError ? (
            <Text style={styles.stateText}>Some data failed to load. Showing fallback content.</Text>
          ) : null}
        </View>

        <View style={styles.section}>
          <TouchableOpacity
            activeOpacity={0.85}
            style={styles.startButton}
            onPress={handleStartWorkout}
            accessibilityRole="button"
          >
            <Text style={styles.startButtonText}>START WORKOUT</Text>
          </TouchableOpacity>

          <TouchableOpacity
            activeOpacity={0.85}
            style={styles.quickStartButton}
            onPress={handleQuickStart}
            accessibilityRole="button"
          >
            <Text style={styles.quickStartTitle}>Quick Start - Push Day</Text>
            <Text style={styles.quickStartSubtitle}>One-tap placeholder flow</Text>
          </TouchableOpacity>
        </View>

        <ResumeCard workout={activeWorkoutQuery.data ?? null} onPress={handleResumeWorkout} />

        <LastSessionCard onPress={handleOpenHistory} />

        <WeeklyProgressCard onPress={handleOpenCharts} />

        <DeloadBanner />
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: colors.background
  },
  content: {
    paddingHorizontal: spacing.md,
    paddingTop: spacing.md,
    paddingBottom: spacing.lg,
    rowGap: spacing.lg
  },
  section: {
    rowGap: 12
  },
  greeting: {
    color: colors.textMuted,
    ...Typography.subheading
  },
  stateText: {
    color: colors.textMuted,
    ...Typography.body
  },
  startButton: {
    height: 64,
    borderRadius: 14,
    backgroundColor: colors.primary,
    alignItems: "center",
    justifyContent: "center",
    shadowColor: colors.primary,
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.24,
    shadowRadius: 10,
    elevation: 6
  },
  startButtonText: {
    color: colors.background,
    fontSize: 18,
    fontWeight: "800",
    letterSpacing: 0.8
  },
  quickStartButton: {
    backgroundColor: colors.surface,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: colors.border,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.md,
    rowGap: spacing.xs
  },
  quickStartTitle: {
    color: colors.text,
    ...Typography.subheading
  },
  quickStartSubtitle: {
    color: colors.textMuted,
    ...Typography.body
  }
});
