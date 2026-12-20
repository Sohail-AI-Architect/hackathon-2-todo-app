import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { AuthProvider } from "@/lib/auth-provider";
import { ThemeProvider } from "@/components/providers/theme-provider";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });

const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || "https://hackathon-2-todo-app-six.vercel.app";

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f7f4ed" },
    { media: "(prefers-color-scheme: dark)", color: "#080f20" },
  ],
};

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: {
    default: "TaskFlow — AI Todo Workspace",
    template: "%s | TaskFlow",
  },
  description:
    "TaskFlow is a premium AI-powered todo workspace: manage tasks, track progress, and chat with an assistant in a polished dark/light interface.",
  applicationName: "TaskFlow",
  keywords: ["todo app", "task manager", "AI chatbot", "Next.js", "FastAPI", "productivity"],
  alternates: { canonical: "/" },
  openGraph: {
    type: "website",
    url: "/",
    siteName: "TaskFlow",
    title: "TaskFlow — AI Todo Workspace",
    description: "Manage tasks, track progress, and chat with an AI assistant in a premium dark/light workspace.",
    images: [{ url: "/opengraph-image", width: 1200, height: 630, alt: "TaskFlow AI Todo Workspace" }],
  },
  twitter: {
    card: "summary_large_image",
    title: "TaskFlow — AI Todo Workspace",
    description: "A premium AI-powered todo workspace with tasks, analytics, and chat.",
    images: ["/opengraph-image"],
  },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.variable} font-sans antialiased`}>
        <ThemeProvider>
          <AuthProvider>
            <div className="app-shell min-h-screen bg-[var(--bg)] text-[var(--text)]">
              {children}
            </div>
          </AuthProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
