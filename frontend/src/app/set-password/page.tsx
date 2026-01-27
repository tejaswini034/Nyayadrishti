'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import Button from '@/components/common/Button';
import { api } from '@/lib/api';
import { Lock, AlertCircle } from 'lucide-react';

export default function SetPasswordPage() {
  const router = useRouter();
  const { user, token, logout } = useAuth();
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [checkingAuth, setCheckingAuth] = useState(true);

  // Check authentication and first login status
  useEffect(() => {
    const checkAuth = async () => {
      console.log('Set-password: checking auth');
      if (!token) {
        console.log('Set-password: no token, redirect to login');
        router.push('/login');
        return;
      }

      try {
        console.log('Set-password: fetching user data');
        // Get fresh user data to check is_first_login
        const userData = await api.auth.getMe(token);
        console.log('Set-password: userData', userData);
        
        // Check if user needs to set password
        if (!userData.is_first_login) {
          console.log('Set-password: not first login, redirect to dashboard');
          // User has already set password, redirect to dashboard
          if (userData.role === 'judge') {
            router.push('/judge/dashboard');
          } else if (userData.role === 'lawyer') {
            router.push('/lawyer/dashboard');
          } else {
            router.push('/');
          }
          return;
        }
        console.log('Set-password: first login, staying on page');
      } catch (error) {
        console.error('Set-password: Failed to check auth status:', error);
        router.push('/login');
      } finally {
        setCheckingAuth(false);
      }
    };

    checkAuth();
  }, [token, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    if (!token) {
      setError('No authentication token found');
      return;
    }

    if (newPassword !== confirmPassword) {
      setError('New passwords do not match');
      return;
    }

    if (newPassword.length < 6) {
      setError('Password must be at least 6 characters');
      return;
    }

    setLoading(true);
    try {
      await api.auth.changePassword(currentPassword, newPassword, token);
      setSuccess('Password changed successfully! Redirecting to dashboard...');
      
      // Update local storage with new user data
      try {
        const updatedUser = await api.auth.getMe(token);
        localStorage.setItem('auth_user', JSON.stringify(updatedUser));
      } catch (err) {
        console.error('Failed to refresh user data:', err);
      }

      // Redirect after delay
      setTimeout(() => {
        const role = user?.role;
        if (role === 'judge') {
          router.push('/judge/dashboard');
        } else if (role === 'lawyer') {
          router.push('/lawyer/dashboard');
        } else {
          router.push('/');
        }
      }, 2000);
    } catch (err: any) {
      console.error('Password change error:', err);
      setError(err.message || 'Failed to change password. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  if (checkingAuth) {
    return (
      <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center p-8">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#0f172a] mx-auto mb-4"></div>
          <p className="text-lg">Checking authentication...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center p-8">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-[#0f172a] rounded-2xl mb-4">
            <Lock className="h-8 w-8 text-[#f8fafc]" />
          </div>
          <h1 className="text-3xl font-bold text-[#0f172a] mb-2">Set New Password</h1>
          <p className="text-gray-600">Welcome, {user?.name}</p>
          <p className="text-sm text-gray-500">First time login requires password change</p>
        </div>

        <div className="bg-white rounded-2xl border border-gray-200 p-8 shadow-lg">
          <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <div className="flex items-start space-x-3">
              <AlertCircle className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-sm text-blue-800 font-medium">Security Notice</p>
                <p className="text-sm text-blue-700 mt-1">
                  Choose a strong password that you haven't used before. 
                  It must be at least 6 characters long.
                </p>
              </div>
            </div>
          </div>

          <form onSubmit={handleSubmit}>
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Current Temporary Password
                </label>
                <input
                  type="password"
                  value={currentPassword}
                  onChange={(e) => setCurrentPassword(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0f172a] focus:border-transparent"
                  placeholder="Enter current temporary password"
                  required
                  disabled={loading}
                />
                <p className="text-xs text-gray-500 mt-1">
                  Use the password provided for first login (e.g., judge123)
                </p>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  New Password
                </label>
                <input
                  type="password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0f172a] focus:border-transparent"
                  placeholder="Enter new password"
                  required
                  disabled={loading}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Confirm New Password
                </label>
                <input
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#0f172a] focus:border-transparent"
                  placeholder="Confirm new password"
                  required
                  disabled={loading}
                />
              </div>

              {error && (
                <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
                  <p className="text-sm text-red-600">{error}</p>
                </div>
              )}

              {success && (
                <div className="p-3 bg-green-50 border border-green-200 rounded-lg">
                  <p className="text-sm text-green-600">{success}</p>
                </div>
              )}

              <div className="space-y-4">
                <Button
                  type="submit"
                  variant="primary"
                  size="lg"
                  fullWidth
                  loading={loading}
                  className="py-3"
                >
                  Change Password
                </Button>

                <Button
                  type="button"
                  variant="outline"
                  size="lg"
                  fullWidth
                  onClick={handleLogout}
                  disabled={loading}
                  className="py-3"
                >
                  Cancel & Logout
                </Button>
              </div>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}