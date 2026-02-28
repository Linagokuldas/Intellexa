import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Intellexa - Enterprise Temporal Knowledge Platform",
  description: "A living, time-aware knowledge brain for organizations that ingests data from tools like Slack, Jira, Confluence, GitHub, and uses AI to extract entities, relationships, and events.",
  keywords: ["knowledge management", "AI", "temporal graph", "enterprise", "SaaS"],
  authors: [{ name: "Intellexa Team" }],
  viewport: "width=device-width, initial-scale=1",
  themeColor: "#000000",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={`${inter.variable} font-sans antialiased`}
      >
        {children}
      </body>
    </html>
  );
}
