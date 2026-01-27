import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import Navbar from '@/components/layout/Navbar';
import SidebarWrapper from '@/components/layout/SidebarWrapper';
import { Providers } from './providers';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'Nyayadrishti - Judicial Case Management Dashboard',
  description: 'For faster case disposal, effective monitoring, and transparent access to case insights.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.className} bg-[#f8fafc] text-[#0f172a] min-h-screen`}>
        <Providers>
          <Navbar />
          <SidebarWrapper>
            {children}
          </SidebarWrapper>
        </Providers>
      </body>
    </html>
  );
}