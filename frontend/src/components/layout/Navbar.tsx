'use client';

import { useState, useEffect } from 'react';
import { useTheme } from 'next-themes';
import { useLanguage } from '@/contexts/LanguageContext';
import { useAuth } from '@/contexts/AuthContext';
import { useRouter } from 'next/navigation';
import { LANGUAGES } from '@/lib/constants';
import { Search, Sun, Moon, User, LogOut } from 'lucide-react';
//import { Link } from "react-router-dom"


export default function Navbar() {
  const { theme, setTheme } = useTheme();
  const { language, setLanguage, t } = useLanguage();
  const { user, logout, isAuthenticated } = useAuth();
  const router = useRouter();
  
  const [searchType, setSearchType] = useState<'cnr' | 'judge' | 'lawyer'>('cnr');
  const [searchQuery, setSearchQuery] = useState('');
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    
    switch (searchType) {
      case 'cnr':
        router.push(`/search?type=cnr&q=${searchQuery}`);
        break;
      case 'judge':
        router.push(`/search?type=judge&q=${searchQuery}`);
        break;
      case 'lawyer':
        router.push(`/search?type=lawyer&q=${searchQuery}`);
        break;
    }
    setSearchQuery('');
  };

  const handleGoHome = () => {
    router.push('/')
  }

  const handleLogin = () => {
    router.push('/login');
  };

  const handleLogout = () => {
    logout();
    router.push('/');
  };

  const handleGoToDashboard = () => {
  if (!user?.role) return;

  if (user.role === 'judge') {
    router.push('/judge/dashboard');
  } else if (user.role === 'lawyer') {
    router.push('/lawyer/dashboard');
  }
};

  if (!mounted) return null;

  return (
    <nav className="fixed top-0 left-0 right-0 h-16 bg-[#f8fafc] text-[#0f172a] border-b border-gray-200 z-50">
      <div className="h-full px-6 flex items-center justify-between">
        {/* Left: Logo */}
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 flex items-center justify-center">
              <img
                src="/logo.png"
                alt="App logo"
                className="w-8 h-8 rounded object-contain"
              />
            </div>

            {/*y<Link to = "/" className = "font-bold text -xl cursor-pointer">Nyayadrishti</Link>*/}
            <button
             onClick = {handleGoHome}
             className = "font-bold text-xl">
              Nyayadrishti
            </button>
          </div>
        </div>

        {/* Center: Search */}
        <div className="flex-1 max-w-2xl mx-8">
          <form onSubmit={handleSearch} className="flex items-center space-x-2">
            <div className="relative flex-1">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <Search className="h-5 w-5 text-gray-400" />
              </div>
              <select
                value={searchType}
                onChange={(e) => setSearchType(e.target.value as any)}
                className="absolute left-10 top-1/2 transform -translate-y-1/2 bg-transparent border-none text-sm focus:outline-none focus:ring-0"
              >
                <option value="cnr">CNR</option>
                <option value="judge">Judge</option>
                <option value="lawyer">Lawyer</option>
              </select>
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value.toUpperCase())}
                placeholder="Enter search term..."
                className="w-full pl-32 pr-4 py-2 bg-white border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <button
              type="submit"
              className="px-4 py-2 bg-[#0f172a] text-[#f8fafc] rounded-lg hover:bg-gray-800 transition"
            >
              Search
            </button>
          </form>
        </div>

        {/* Right: Controls */}
        <div className="flex items-center space-x-4">
          {/* Theme Toggle */}
          <button
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="p-2 rounded-lg hover:bg-gray-200 transition"
            aria-label="Toggle theme"
          >
            {theme === 'dark' ? (
              <Sun className="h-5 w-5" />
            ) : (
              <Moon className="h-5 w-5" />
            )}
          </button>

          {/* Language Selector */}
          <div className="relative">
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="appearance-none bg-transparent border border-gray-300 rounded-lg px-3 py-1 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {LANGUAGES.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.code.toUpperCase()}
                </option>
              ))}
            </select>
          </div>

          {/* Auth Button */}
          {isAuthenticated ? (
            <div className="flex items-center space-x-3">
              <button
                onClick={handleGoToDashboard}
                className="flex items-center space-x-2 px-3 py-1.5 rounded-lg"
                title="Go to dashboard"
              >
                <User className="h-5 w-5" />
                <span className="text-sm font-medium">
                  {user?.name}
                </span>
              </button>

              <button
                onClick={handleLogout}
                className="flex items-center space-x-1 px-3 py-1.5 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
              >
                <LogOut className="h-4 w-4" />
                <span>Logout</span>
              </button>
            </div>
          ) : (
            <button
              onClick={handleLogin}
              className="px-4 py-2 bg-[#0f172a] text-[#f8fafc] rounded-lg hover:bg-gray-800 transition"
            >
              Login
            </button>
          )}
        </div>
      </div>
    </nav>
  );
}