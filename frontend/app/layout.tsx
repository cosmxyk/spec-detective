import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Spec Detective",
  description: "AI 기반 요구사항 분석 및 개발 명세 플랫폼",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="ko">
      <body className="min-h-screen">{children}</body>
    </html>
  );
}
