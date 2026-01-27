'use client';

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { api } from '@/lib/api';
import { User } from '@/lib/types';

interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (username: string, password: string) => Promise<User>;
  logout: () => void;
  isLoading: boolean;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [authLoading, setAuthLoading] = useState(true);

  useEffect(() => {
    // Check for stored token on mount
    const storedToken = localStorage.getItem('access_token');
    const storedUser = localStorage.getItem('auth_user');
    
    if (storedToken && storedUser) {
      setToken(storedToken);
      const parsedUser = JSON.parse(storedUser);
      setUser(parsedUser);
      
      // Verify token validity
      verifyToken(storedToken);
    }
    setAuthLoading(false);
  }, []);

  const verifyToken = async (tokenToVerify: string) => {
    try {
      console.log('AuthContext: verifying token');
      const userData = await api.auth.getMe(tokenToVerify);
      setUser(userData);
      localStorage.setItem('auth_user', JSON.stringify(userData));
    } catch (error) {
      console.error('Token verification failed:', error);
      // Token invalid, clear storage
      logout();
    }
  };

  const login = async (username: string, password: string) => {
    setIsLoading(true);
    try {
      console.log('Attempting login with:', { username, password });
      
      const tokenData = await api.auth.login(username, password);
      console.log('Login response:', tokenData);
      
      if (!tokenData.access_token) {
        throw new Error('No access token received');
      }
      
      setToken(tokenData.access_token);
      
      const userData = await api.auth.getMe(tokenData.access_token);
      console.log('User data:', userData);
      
      setUser(userData);

      localStorage.setItem('access_token', tokenData.access_token);
      localStorage.setItem('auth_user', JSON.stringify(userData));
      
      return userData;
    } catch (error: any) {
      console.error('Login failed:', error);
      // Provide more specific error messages
      if (error.message.includes('422')) {
        throw new Error('Invalid username or password format');
      } else if (error.message.includes('401')) {
        throw new Error('Invalid username or password');
      } else if (error.message.includes('404')) {
        throw new Error('User not found');
      } else {
        throw new Error('Login failed. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const logout = () => {
    if (token) {
      api.auth.logout(token).catch(console.error);
    }
    setUser(null);
    setToken(null);
    localStorage.removeItem('access_token');
    localStorage.removeItem('auth_user');
    window.location.href = '/';
  };

  const value: AuthContextType = {
    user,
    token,
    login,
    logout,
    isLoading,
    isAuthenticated: !!user && !!token,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}