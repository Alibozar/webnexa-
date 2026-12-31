import type { Metadata } from "next";
import type { ReactNode } from "react";

const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || "https://webnexa.uz";

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: { default: "WEBNEXA — Digital Studio", template: "%s | WEBNEXA" },
  description: "WEBNEXA — websites, e-commerce, CRM and custom digital solutions.",
  applicationName: "WEBNEXA",
  openGraph: {
    type: "website",
    siteName: "WEBNEXA",
    title: "WEBNEXA — Digital Studio",
    description: "Websites, e-commerce, CRM and custom digital solutions."
  },
  twitter: {
    card: "summary_large_image",
    title: "WEBNEXA — Digital Studio",
    description: "Websites, e-commerce, CRM and custom digital solutions."
  }
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return <html><body>{children}</body></html>;
}
