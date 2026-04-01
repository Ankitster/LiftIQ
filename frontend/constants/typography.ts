import type { TextStyle } from "react-native";

interface TypographyScale {
  brand: TextStyle;
  heading: TextStyle;
  subheading: TextStyle;
  body: TextStyle;
}

export const Typography: TypographyScale = {
  brand: {
    fontSize: 24,
    fontWeight: "800",
    letterSpacing: 1.2
  },
  heading: {
    fontSize: 18,
    fontWeight: "700"
  },
  subheading: {
    fontSize: 16,
    fontWeight: "600"
  },
  body: {
    fontSize: 14,
    fontWeight: "400"
  }
};

export default Typography;
