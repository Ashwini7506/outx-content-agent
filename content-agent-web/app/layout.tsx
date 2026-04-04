import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "ContentAgent — OutX.AI",
  description: "Autonomous content creation for OutX.AI. Writes LinkedIn posts, blog articles, Reddit comments, newsletters, and more — daily, without a human in the loop.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={inter.className}>
      <body className="bg-white text-zinc-900 antialiased">{children}</body>
    </html>
  );
}
