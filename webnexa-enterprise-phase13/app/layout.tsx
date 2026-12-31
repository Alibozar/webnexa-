import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata = {
  title: 'WEBNEXA — Digital Solutions & Software Development',
  description: 'WEBNEXA builds high-performing websites, e-commerce platforms and business software for ambitious companies.',
  metadataBase: new URL('https://webnexa.uz'),
  openGraph: { title: 'WEBNEXA — Build what is next', description: 'Digital products engineered for business growth.', type: 'website' }
};
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
 return <html lang="uz"><body>{children}</body></html>;
}
