import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: { default: "WEBNEXA — Digital Studio", template: "%s | WEBNEXA" },
  description: "WEBNEXA — websites, e-commerce, CRM and custom digital solutions."
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return <html><body>{children}</body></html>;
}