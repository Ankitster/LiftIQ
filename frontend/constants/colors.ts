export const colors = {
  background: "#1A1A2E",
  surface: "#16213E",
  primary: "#E94560",
  primaryMuted: "#0F3460",
  text: "#FFFFFF",
  textMuted: "#6B7280",
  success: "#22C55E",
  warning: "#F59E0B",
  border: "#1F2937"
} as const;

export type ColorToken = keyof typeof colors;

export default colors;
