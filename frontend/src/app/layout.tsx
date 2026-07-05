import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PulseAI — Real-Time Market Intelligence Agent",
  description:
    "Multimodal AI-powered market intelligence: live prices, candlestick chart analysis, news RAG, and voice briefings. Built with Groq, LangGraph, ChromaDB, and edge-tts.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-[#0d1117] text-white overflow-hidden h-screen">
        {children}
      </body>
    </html>
  );
}
