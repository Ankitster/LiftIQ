export const colors = {
  background: "#000000",
  surface: "#111111",
  surfaceElevated: "#1A1A1A",
  primary: "#22C55E",
  warning: "#F97316",
  text: "#FFFFFF",
  textMuted: "#9CA3AF",
  border: "#1F2937",
  successTint: "#0F2918"
} as const;

export type ColorToken = keyof typeof colors;

export default colors;
