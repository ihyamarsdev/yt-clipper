"use client";

import { createTheme, ThemeProvider, CssBaseline } from "@mui/material";

const theme = createTheme({
  palette: {
    mode: "light",
    primary: {
      main: "#6367ff",
      light: "#8494ff",
      dark: "#4a4fd4",
      contrastText: "#ffffff",
    },
    secondary: {
      main: "#8494ff",
      light: "#c9beff",
      dark: "#6367ff",
      contrastText: "#1a1a2e",
    },
    background: {
      default: "#fdfdbf",
      paper: "#ffffff",
    },
    text: {
      primary: "#1a1a2e",
      secondary: "rgba(26, 26, 46, 0.7)",
    },
    success: {
      main: "#10b981",
      light: "rgba(16, 185, 129, 0.15)",
    },
    error: {
      main: "#ef4444",
      light: "rgba(239, 68, 68, 0.12)",
    },
  },
  typography: {
    fontFamily: "var(--font-body), sans-serif",
    h1: {
      fontFamily: "var(--font-display), serif",
      fontWeight: 600,
    },
    h2: {
      fontFamily: "var(--font-display), serif",
      fontWeight: 600,
    },
    h3: {
      fontFamily: "var(--font-display), serif",
      fontWeight: 600,
    },
    h4: {
      fontFamily: "var(--font-display), serif",
      fontWeight: 600,
    },
    h5: {
      fontFamily: "var(--font-display), serif",
      fontWeight: 600,
    },
    h6: {
      fontFamily: "var(--font-display), serif",
      fontWeight: 600,
    },
  },
  shape: {
    borderRadius: 16,
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 9999,
          textTransform: "none",
          fontWeight: 600,
        },
        contained: {
          boxShadow: "0 4px 14px rgba(99, 103, 255, 0.25)",
          "&:hover": {
            boxShadow: "0 6px 20px rgba(99, 103, 255, 0.35)",
          },
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 16,
          boxShadow: "0 4px 24px rgba(99, 103, 255, 0.08)",
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          borderRadius: 16,
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          "& .MuiOutlinedInput-root": {
            borderRadius: 12,
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 9999,
        },
      },
    },
  },
});

export function ThemeRegistry({ children }: { children: React.ReactNode }) {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      {children}
    </ThemeProvider>
  );
}
