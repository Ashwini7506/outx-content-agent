import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "SEOAgent — OutX.AI",
  description: "Autonomous SEO intelligence for OutX.AI. Keyword gaps, meta rewrites, page analysis, AEO audits, and content improvement briefs — every week, automatically.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={inter.className}>
      <body className="bg-white text-zinc-900 antialiased">{children}</body>
    </html>
  );
}
