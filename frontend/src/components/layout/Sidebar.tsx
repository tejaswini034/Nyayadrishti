'use client';

import { usePathname, useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { useLanguage } from '@/contexts/LanguageContext';
import {
  BarChart3,
  BrainCircuit,
  AlertTriangle,
  Search,
  LogIn,
  LogOut,
  LayoutDashboard,
} from 'lucide-react';


export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, isAuthenticated, logout } = useAuth();
  const { t } = useLanguage();

  const isHomePage = pathname === '/';
  if (isHomePage) return null;

  const getDashboardHref = () => {
    if (user?.role === 'judge') {
      return '/judge/dashboard';
    } else if (user?.role === 'lawyer') {
      return '/lawyer/dashboard';
    }
    return '/login'; // Fallback
  };

  const menuItems = [
    ...(isAuthenticated
      ? [
          {
            name: t('dashboard'),
            href: getDashboardHref(),
            icon: LayoutDashboard,
            current: pathname === '/judge/dashboard' || pathname === '/lawyer/dashboard',
          },
        ]
      : []),
    {
      name: t('analytics'),
      href: '/analytics',
      icon: BarChart3,
      current: pathname === '/analytics',
    },
    {
      name: t('predictions'),
      href: '/predictions',
      icon: BrainCircuit,
      current: pathname === '/predictions',
    },
    {
      name: t('anomaly'),
      href: '/anomaly-detection',
      icon: AlertTriangle,
      current: pathname === '/anomaly-detection',
    },
  ];

  const handleNavigation = (href: string) => {
    router.push(href);
  };

  const handleAuth = () => {
    if (isAuthenticated) {
      logout();
      router.push('/');
    } else {
      router.push('/login');
    }
  };

  return (
    <div className="fixed left-0 top-16 h-[calc(100vh-4rem)] w-64 bg-[#f8fafc] text-[#0f172a] border-r border-gray-200 z-40">
      <div className="h-full flex flex-col">
        
        {/* Navigation */}
        <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
          {menuItems.map((item) => (
            <button
              key={item.name}
              onClick={() => handleNavigation(item.href)}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition ${
                item.current
                  ? 'bg-[#0f172a] text-[#f8fafc]'
                  : 'hover:bg-gray-200'
              }`}
            >
              <item.icon className="h-5 w-5" />
              <span className="font-medium">{item.name}</span>
            </button>
          ))}
        </nav>

        {/* Auth Section */}
        <div className="p-4 border-t border-gray-200">
          <button
            onClick={handleAuth}
            className={`w-full flex items-center justify-center space-x-2 px-4 py-3 rounded-lg transition ${
              isAuthenticated
                ? 'bg-red-600 text-white hover:bg-red-700'
                : 'bg-[#0f172a] text-[#f8fafc] hover:bg-gray-800'
            }`}
          >
            {isAuthenticated ? (
              <>
                <LogOut className="h-5 w-5" />
                <span className="font-medium">{t('logout')}</span>
              </>
            ) : (
              <>
                <LogIn className="h-5 w-5" />
                <span className="font-medium">{t('login')}</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}