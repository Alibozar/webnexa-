import type { MetadataRoute } from "next";

const locales = ["uz", "ru", "en"] as const;
const paths = ["", "/services", "/pricing", "/portfolio", "/contact", "/privacy"];

export default function sitemap(): MetadataRoute.Sitemap {
  const baseUrl = (process.env.NEXT_PUBLIC_SITE_URL || "https://webnexa.uz").replace(/\/$/, "");
  const lastModified = new Date();
  return locales.flatMap((locale) =>
    paths.map((path) => ({
      url: `${baseUrl}/${locale}${path}`,
      lastModified,
      changeFrequency: path === "" ? "weekly" as const : "monthly" as const,
      priority: path === "" ? 1 : path === "/contact" ? 0.8 : 0.7
    }))
  );
}
