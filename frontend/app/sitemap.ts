import type { MetadataRoute } from "next";
export default function sitemap(): MetadataRoute.Sitemap {
  const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || "https://hackathon-2-todo-app-six.vercel.app";
  const now = new Date();
  return ["/", "/login", "/signup", "/dashboard", "/chat"].map((p) => ({ url: `${siteUrl}${p}`, lastModified: now, changeFrequency: "weekly" as const, priority: p === "/" ? 1 : 0.7 }));
}
