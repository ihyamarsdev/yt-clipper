import type { Metadata } from "next";
import { DM_Sans, Playfair_Display } from "next/font/google";

import { SiteHeader } from "../components/SiteHeader";
import { SiteFooter } from "../components/SiteFooter";
import { ThemeRegistry } from "../components/ThemeRegistry";

import "./globals.css";

const dmSans = DM_Sans({
  subsets: ["latin"],
  variable: "--font-body",
});

const playfairDisplay = Playfair_Display({
  subsets: ["latin"],
  variable: "--font-display",
});

export const metadata: Metadata = {
  title: "YT Clipper",
  description: "Create short clips from any YouTube video in seconds.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${dmSans.variable} ${playfairDisplay.variable}`}>
      <body>
        <ThemeRegistry>
          <div style={{ display: "flex", flexDirection: "column", minHeight: "100vh" }}>
            <SiteHeader />
            <div style={{ flex: 1 }}>{children}</div>
            <SiteFooter />
          </div>
        </ThemeRegistry>
      </body>
    </html>
  );
}
