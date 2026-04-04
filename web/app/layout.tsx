import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "OutX Autonomous Marketing — SEO Agent + Content Agent",
  description: "Two AI agents that run OutX's entire marketing operation. The SEO agent audits rankings weekly and hands off to the content agent, which writes and publishes daily — automatically.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={inter.className}>
      <body className="text-zinc-900 antialiased" style={{ backgroundColor: "#F7F4EF" }}>{children}</body>
    </html>
  );
}
