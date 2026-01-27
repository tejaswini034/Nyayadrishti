'use client';

import { usePathname } from 'next/navigation';
import Sidebar from './Sidebar';

export default function SidebarWrapper({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isHomePage = pathname === '/';
  
  return (
    <div className="flex min-h-screen pt-16"> {/* Add padding for navbar */}
      {!isHomePage && <Sidebar />}
      <main className={`flex-1 transition-all duration-300 ${!isHomePage ? 'md:pl-64' : ''}`}>
        {children}
      </main>
    </div>
  );
}