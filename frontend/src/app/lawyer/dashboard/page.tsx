'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { api } from '@/lib/api';
import StatCard from '@/components/common/StatCard';
import Button from '@/components/common/Button';
import SeverityBadge from '@/components/common/SeverityBadge';
import { 
  User, 
  Briefcase, 
  Calendar, 
  Bell,
  FileText,
  TrendingUp,
  Clock,
  Plus,
  Search,
  AlertTriangle
} from 'lucide-react';

interface LawyerDashboardData {
  lawyer_profile: {
    name: string;
    practice_areas: string;
    years_experience: number;
    firm_name: string;
    user_id: number;
  };
  analytics: {
    metrics: {
      practice_areas: string;
      years_experience: number;
      active_cases: number;
      success_rate: number;
      firm_name: string;
    };
    case_type_distribution: Array<{ case_type: string; count: number }>;
    case_summary: {
      total_cases: number;
      pending_cases: number;
      disposed_cases: number;
      success_rate: number;
    };
  };
  reminders_and_deadlines: {
    upcoming_hearings: Array<{
      cnr_number: string;
      case_number: string;
      hearing_date: string;
      days_until: number;
      stage: string;
      court: string;
      judge: string;
      urgency: string;
    }>;
    filing_deadlines: Array<{
      cnr_number: string;
      deadline_type: string;
      due_date: string;
      days_remaining: number;
      priority: string;
    }>;
    urgent_cases: Array<{
      cnr_number: string;
      case_number: string;
      urgency_score: number;
      days_pending: number;
      stage: string;
      reason: string;
    }>;
    summary: {
      hearings_this_week: number;
      deadlines_this_week: number;
      total_urgent_cases: number;
    };
  };
  cases_summary: {
    total_active: number;
    cases: Array<{
      cnr_number: string;
      case_number: string;
      case_type: string;
      role: string;
      current_stage: string;
      days_pending: number;
      next_hearing_date: string | null;
      urgency_score: number;
      court: string;
      judge: string;
    }>;
    by_stage: Record<string, number>;
  };
  notes_and_reminders: {
    recent_notes: Array<{
      cnr_number: string;
      notes_preview: string;
      updated_at: string | null;
      has_notes: boolean;
    }>;
    upcoming_reminders: Array<{
      cnr_number: string;
      description: string;
      reminder_date: string;
      days_until: number;
      priority: string;
      is_overdue: boolean;
    }>;
    summary: {
      total_notes: number;
      total_reminders: number;
      overdue_reminders: number;
    };
  };
  quick_actions?: Array<{
    action: string;
    endpoint: string;
    method: string;
  }>;
}

export default function LawyerDashboardPage() {
  const router = useRouter();
  const { user, token, isAuthenticated } = useAuth();
  const [dashboard, setDashboard] = useState<LawyerDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');
  const [noteModal, setNoteModal] = useState({
    open: false,
    cnr: '',
    notes: '',
  });
  const [reminderModal, setReminderModal] = useState({
    open: false,
    cnr: '',
    date: '',
    description: '',
    priority: 'medium',
  });

  useEffect(() => {
    console.log('Lawyer dashboard: useEffect, isAuthenticated:', isAuthenticated, 'user:', user);
    if (!isAuthenticated) {
      console.log('Lawyer dashboard: not authenticated, redirect to login');
      router.push('/login');
      return;
    }
    if (user?.role !== 'lawyer') {
      console.log('Lawyer dashboard: wrong role, user.role:', user?.role);
      if (user?.role === 'judge') {
        router.push('/judge/dashboard');
      } else {
        router.push('/login');
      }
      return;
    }
    console.log('Lawyer dashboard: fetching dashboard');
    fetchDashboard();
  }, [isAuthenticated, user, router]);

  const fetchDashboard = async () => {
    if (!token) return;
    
    setLoading(true);
    try {
      const data = await api.lawyers.getDashboard(token);
      console.log('Dashboard data received:', data);
      setDashboard(data);
    } catch (error) {
      console.error('Failed to fetch dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateNote = async () => {
    if (!token || !noteModal.cnr || !noteModal.notes) return;

    try {
      await api.lawyers.createNote(noteModal.cnr, noteModal.notes, token);
      setNoteModal({ open: false, cnr: '', notes: '' });
      fetchDashboard(); // Refresh data
    } catch (error) {
      console.error('Failed to create note:', error);
      alert('Failed to create note. Please try again.');
    }
  };

  const handleCreateReminder = async () => {
    if (!token || !reminderModal.cnr || !reminderModal.date || !reminderModal.description) return;

    try {
      await api.lawyers.createReminder(
        reminderModal.cnr,
        reminderModal.date,
        reminderModal.description,
        reminderModal.priority,
        token
      );
      setReminderModal({ open: false, cnr: '', date: '', description: '', priority: 'medium' });
      fetchDashboard(); // Refresh data
    } catch (error) {
      console.error('Failed to create reminder:', error);
      alert('Failed to create reminder. Please try again.');
    }
  };

  const handleMarkReminderComplete = async (reminderId: number) => {
    if (!token) return;
    
    try {
      // This endpoint needs to be implemented in the backend
      // For now, we'll just refetch
      alert('Marking reminder complete functionality needs backend implementation');
      fetchDashboard();
    } catch (error) {
      console.error('Failed to mark reminder complete:', error);
    }
  };

  if (loading) {
    return (
      <div className="p-8">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#0f172a]"></div>
        </div>
      </div>
    );
  }

  if (!dashboard) {
    return (
      <div className="p-8">
        <div className="text-center py-12">
          <User className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-xl font-semibold mb-2">No Dashboard Data</h3>
          <p className="text-gray-600 mb-6">Unable to load lawyer dashboard data.</p>
          <Button variant="primary" onClick={fetchDashboard}>
            Retry
          </Button>
        </div>
      </div>
    );
  }

  const stats = [
    {
      title: 'Active Cases',
      value: dashboard.analytics.metrics.active_cases?.toLocaleString() || '0',
      icon: FileText,
      trend: 'up',
      trendValue: '+5%',
    },
    {
      title: 'Success Rate',
      value: `${dashboard.analytics.metrics.success_rate?.toFixed(1) || '0'}%`,
      icon: TrendingUp,
      description: 'Based on disposed cases',
    },
    {
      title: 'Years Experience',
      value: dashboard.analytics.metrics.years_experience || '0',
      icon: Briefcase,
    },
    {
      title: 'Hearings This Week',
      value: dashboard.reminders_and_deadlines.summary.hearings_this_week || '0',
      icon: Calendar,
    },
  ];

  const tabs = [
    { id: 'overview', label: 'Overview', icon: User },
    { id: 'cases', label: 'My Cases', icon: FileText },
    { id: 'reminders', label: 'Reminders', icon: Bell },
    { id: 'notes', label: 'Notes', icon: FileText },
  ];

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <div>
            <div className="flex items-center space-x-3 mb-2">
              <User className="h-8 w-8 text-blue-600" />
              <div>
                <h1 className="text-3xl font-bold text-[#0f172a]">Lawyer Dashboard</h1>
                <p className="text-gray-600">Welcome, {dashboard.lawyer_profile.name}</p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">
                {dashboard.lawyer_profile.firm_name}
              </span>
              <span className="text-sm text-gray-600">•</span>
              <span className="text-sm text-gray-600">
                {dashboard.lawyer_profile.practice_areas}
              </span>
              <span className="text-sm text-gray-600">•</span>
              <span className="text-sm text-gray-600">
                {dashboard.lawyer_profile.years_experience} years experience
              </span>
            </div>
          </div>
          <div className="flex space-x-3">
            <Button
              variant="outline"
              onClick={() => setNoteModal({ open: true, cnr: '', notes: '' })}
              className="flex items-center space-x-2"
            >
              <Plus className="h-4 w-4" />
              <span>Add Note</span>
            </Button>
            <Button
              variant="primary"
              onClick={() => setReminderModal({ ...reminderModal, open: true })}
              className="flex items-center space-x-2"
            >
              <Bell className="h-4 w-4" />
              <span>Set Reminder</span>
            </Button>
          </div>
        </div>
      </div>

      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat, index) => (
          <StatCard
            key={index}
            title={stat.title}
            value={stat.value}
            description={stat.description}
            icon={stat.icon}
            trend={stat.trend as any}
            trendValue={stat.trendValue}
          />
        ))}
      </div>

      {/* Tabs */}
      <div className="mb-8">
        <div className="flex space-x-1 border-b border-gray-200">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-4 py-3 text-sm font-medium border-b-2 transition ${
                activeTab === tab.id
                  ? 'border-[#0f172a] text-[#0f172a]'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <div className="flex items-center space-x-2">
                <tab.icon className="h-4 w-4" />
                <span>{tab.label}</span>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      <div className="bg-white rounded-2xl border border-gray-200 shadow-sm">
        {activeTab === 'overview' && (
          <div className="p-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* Upcoming Hearings */}
              <div>
                <h3 className="text-lg font-semibold mb-4">Upcoming Hearings</h3>
                <div className="space-y-3">
                  {dashboard.reminders_and_deadlines.upcoming_hearings
                    ?.slice(0, 5)
                    .map((hearing, index) => (
                      <div key={index} className="p-3 border border-gray-200 rounded-lg hover:border-blue-300 transition">
                        <div className="flex items-center justify-between mb-2">
                          <div>
                            <p className="font-medium text-sm">{hearing.cnr_number}</p>
                            <p className="text-xs text-gray-600">{hearing.case_number}</p>
                          </div>
                          <SeverityBadge severity={
                            hearing.urgency === 'High' ? 'critical' :
                            hearing.urgency === 'Medium' ? 'medium' : 'low'
                          }>
                            {hearing.urgency}
                          </SeverityBadge>
                        </div>
                        <div className="grid grid-cols-2 gap-2 text-sm">
                          <div>
                            <p className="text-gray-600">Date</p>
                            <p className="font-medium">{hearing.hearing_date}</p>
                          </div>
                          <div>
                            <p className="text-gray-600">Days</p>
                            <p className="font-medium">{hearing.days_until}</p>
                          </div>
                        </div>
                        <div className="mt-2 flex items-center justify-between text-xs">
                          <span className="text-gray-600">{hearing.court}</span>
                          <span className="text-gray-600">Judge: {hearing.judge}</span>
                        </div>
                      </div>
                    ))}
                  {dashboard.reminders_and_deadlines.upcoming_hearings?.length === 0 && (
                    <div className="text-center py-6 border border-dashed border-gray-300 rounded-lg">
                      <Calendar className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                      <p className="text-gray-500 text-sm">No upcoming hearings</p>
                    </div>
                  )}
                </div>
                {dashboard.reminders_and_deadlines.upcoming_hearings?.length > 5 && (
                  <div className="mt-4 text-center">
                    <p className="text-sm text-gray-600">
                      ...and {dashboard.reminders_and_deadlines.upcoming_hearings.length - 5} more hearings
                    </p>
                  </div>
                )}
              </div>

              {/* Urgent Cases */}
              <div>
                <h3 className="text-lg font-semibold mb-4">Urgent Cases</h3>
                <div className="space-y-3">
                  {dashboard.reminders_and_deadlines.urgent_cases
                    ?.slice(0, 5)
                    .map((caseItem, index) => (
                      <div key={index} className="p-3 border border-red-200 bg-red-50 rounded-lg">
                        <div className="flex items-center justify-between mb-2">
                          <div>
                            <p className="font-medium text-sm text-red-800">{caseItem.cnr_number}</p>
                            <p className="text-xs text-red-700">{caseItem.case_number}</p>
                          </div>
                          <div className="text-right">
                            <p className="text-sm font-bold text-red-800">{caseItem.urgency_score}</p>
                            <p className="text-xs text-red-700">Urgency Score</p>
                          </div>
                        </div>
                        <div className="grid grid-cols-2 gap-2 text-sm">
                          <div>
                            <p className="text-red-700">Stage</p>
                            <p className="font-medium">{caseItem.stage}</p>
                          </div>
                          <div>
                            <p className="text-red-700">Days Pending</p>
                            <p className="font-medium">{caseItem.days_pending}</p>
                          </div>
                        </div>
                        <p className="text-xs text-red-700 mt-2">{caseItem.reason}</p>
                      </div>
                    ))}
                  {dashboard.reminders_and_deadlines.urgent_cases?.length === 0 && (
                    <div className="text-center py-6 border border-dashed border-gray-300 rounded-lg">
                      <AlertTriangle className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                      <p className="text-gray-500 text-sm">No urgent cases</p>
                    </div>
                  )}
                </div>

                {/* Case Type Distribution */}
                <div className="mt-8">
                  <h3 className="text-lg font-semibold mb-4">Case Type Distribution</h3>
                  <div className="space-y-2">
                    {dashboard.analytics.case_type_distribution
                      ?.slice(0, 5)
                      .map((item, index) => {
                        const percentage = dashboard.analytics.case_summary?.total_cases 
                          ? (item.count / dashboard.analytics.case_summary.total_cases * 100)
                          : 0;
                        return (
                          <div key={index} className="flex items-center justify-between">
                            <span className="text-sm text-gray-700">{item.case_type}</span>
                            <div className="flex items-center space-x-3">
                              <div className="w-32 h-2 bg-gray-200 rounded-full overflow-hidden">
                                <div 
                                  className="h-full bg-blue-600" 
                                  style={{ 
                                    width: `${percentage}%` 
                                  }}
                                ></div>
                              </div>
                              <span className="text-sm font-medium w-8 text-right">{item.count}</span>
                            </div>
                          </div>
                        );
                      })}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'cases' && (
          <div className="p-6">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold">My Cases</h3>
              <div className="flex items-center space-x-2">
                <Search className="h-4 w-4 text-gray-500" />
                <input
                  type="text"
                  placeholder="Search cases..."
                  className="px-3 py-1.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
                />
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead>
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      CNR
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Role
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Stage
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Days Pending
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Next Hearing
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Urgency
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {dashboard.cases_summary.cases?.slice(0, 10).map((caseItem, index) => (
                    <tr key={index} className="hover:bg-gray-50">
                      <td className="px-4 py-3 whitespace-nowrap">
                        <div>
                          <p className="font-medium text-sm">{caseItem.cnr_number}</p>
                          <p className="text-xs text-gray-500">{caseItem.case_number}</p>
                        </div>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <span className={`px-2 py-1 rounded text-xs ${
                          caseItem.role === 'Petitioner' 
                            ? 'bg-blue-100 text-blue-800' 
                            : 'bg-orange-100 text-orange-800'
                        }`}>
                          {caseItem.role}
                        </span>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <span className="text-sm">{caseItem.current_stage}</span>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <div className="flex items-center">
                          <Clock className="h-4 w-4 text-gray-400 mr-1" />
                          <span>{caseItem.days_pending}</span>
                        </div>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        {caseItem.next_hearing_date ? (
                          <div className="flex items-center">
                            <Calendar className="h-4 w-4 text-gray-400 mr-1" />
                            <span>{caseItem.next_hearing_date}</span>
                          </div>
                        ) : (
                          <span className="text-gray-400">Not scheduled</span>
                        )}
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <SeverityBadge severity={
                          caseItem.urgency_score > 80 ? 'critical' :
                          caseItem.urgency_score > 60 ? 'high' :
                          caseItem.urgency_score > 40 ? 'medium' : 'low'
                        }>
                          {caseItem.urgency_score || 0}
                        </SeverityBadge>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <div className="flex space-x-2">
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => window.open(`/search?type=cnr&q=${caseItem.cnr_number}`, '_blank')}
                          >
                            View
                          </Button>
                          <Button
                            size="sm"
                            variant="primary"
                            onClick={() => setNoteModal({
                              open: true,
                              cnr: caseItem.cnr_number,
                              notes: '',
                            })}
                          >
                            Add Note
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {dashboard.cases_summary.cases?.length === 0 && (
              <div className="text-center py-12">
                <FileText className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <h4 className="text-lg font-semibold mb-2">No Cases Found</h4>
                <p className="text-gray-600">You don't have any active cases.</p>
              </div>
            )}

            {dashboard.cases_summary.cases?.length > 10 && (
              <div className="mt-4 text-center">
                <p className="text-sm text-gray-600">
                  ...and {dashboard.cases_summary.cases.length - 10} more cases
                </p>
              </div>
            )}

            {/* Stage Summary */}
            <div className="mt-8 p-4 bg-gray-50 rounded-lg">
              <h4 className="font-semibold mb-3">Cases by Stage</h4>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {Object.entries(dashboard.cases_summary.by_stage || {})
                  .map(([stage, count]) => (
                    <div key={stage} className="text-center">
                      <p className="text-2xl font-bold">{count}</p>
                      <p className="text-sm text-gray-600">{stage}</p>
                    </div>
                  ))}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'reminders' && (
          <div className="p-6">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold">Reminders & Deadlines</h3>
              <div className="flex items-center space-x-2">
                <Bell className="h-5 w-5 text-amber-600" />
                <span className="text-sm font-medium">
                  {dashboard.notes_and_reminders.summary.total_reminders} reminders
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* Upcoming Reminders */}
              <div>
                <h4 className="font-semibold mb-4">Upcoming Reminders</h4>
                <div className="space-y-3">
                  {dashboard.notes_and_reminders.upcoming_reminders
                    ?.filter((r) => !r.is_overdue)
                    .slice(0, 5)
                    .map((reminder, index) => (
                      <div key={index} className={`p-3 border rounded-lg ${
                        reminder.priority === 'high' ? 'border-red-200 bg-red-50' :
                        reminder.priority === 'medium' ? 'border-amber-200 bg-amber-50' :
                        'border-blue-200 bg-blue-50'
                      }`}>
                        <div className="flex items-center justify-between mb-2">
                          <div>
                            <p className="font-medium text-sm">{reminder.cnr_number}</p>
                            <p className="text-xs text-gray-700">{reminder.description}</p>
                          </div>
                          <SeverityBadge severity={reminder.priority as any}>
                            {reminder.priority}
                          </SeverityBadge>
                        </div>
                        <div className="flex items-center justify-between text-sm">
                          <div className="flex items-center">
                            <Calendar className="h-3 w-3 text-gray-500 mr-1" />
                            <span>{reminder.reminder_date}</span>
                          </div>
                          <span className={`font-medium ${
                            reminder.days_until <= 3 ? 'text-red-600' :
                            reminder.days_until <= 7 ? 'text-amber-600' : 'text-green-600'
                          }`}>
                            {reminder.days_until} days
                          </span>
                        </div>
                      </div>
                    ))}
                  {dashboard.notes_and_reminders.upcoming_reminders?.filter(r => !r.is_overdue).length === 0 && (
                    <div className="text-center py-6 border border-dashed border-gray-300 rounded-lg">
                      <Bell className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                      <p className="text-gray-500 text-sm">No upcoming reminders</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Filing Deadlines */}
              <div>
                <h4 className="font-semibold mb-4">Filing Deadlines</h4>
                <div className="space-y-3">
                  {dashboard.reminders_and_deadlines.filing_deadlines
                    ?.slice(0, 5)
                    .map((deadline, index) => (
                      <div key={index} className="p-3 border border-gray-200 rounded-lg hover:border-blue-300 transition">
                        <div className="flex items-center justify-between mb-2">
                          <div>
                            <p className="font-medium text-sm">{deadline.cnr_number}</p>
                            <p className="text-xs text-gray-600">{deadline.deadline_type}</p>
                          </div>
                          <SeverityBadge severity={deadline.priority.toLowerCase() as any}>
                            {deadline.priority}
                          </SeverityBadge>
                        </div>
                        <div className="flex items-center justify-between text-sm">
                          <div className="flex items-center">
                            <Calendar className="h-3 w-3 text-gray-500 mr-1" />
                            <span>Due: {deadline.due_date}</span>
                          </div>
                          <span className={`font-medium ${
                            deadline.days_remaining <= 3 ? 'text-red-600' :
                            deadline.days_remaining <= 7 ? 'text-amber-600' : 'text-green-600'
                          }`}>
                            {deadline.days_remaining} days left
                          </span>
                        </div>
                      </div>
                    ))}
                  {dashboard.reminders_and_deadlines.filing_deadlines?.length === 0 && (
                    <div className="text-center py-6 border border-dashed border-gray-300 rounded-lg">
                      <FileText className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                      <p className="text-gray-500 text-sm">No filing deadlines</p>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Overdue Reminders */}
            {dashboard.notes_and_reminders.summary.overdue_reminders > 0 && (
              <div className="mt-8">
                <h4 className="font-semibold mb-4 text-red-700">Overdue Reminders</h4>
                <div className="space-y-3">
                  {dashboard.notes_and_reminders.upcoming_reminders
                    ?.filter((r) => r.is_overdue)
                    .slice(0, 3)
                    .map((reminder, index) => (
                      <div key={index} className="p-3 border border-red-300 bg-red-50 rounded-lg">
                        <div className="flex items-center justify-between mb-2">
                          <div>
                            <p className="font-medium text-sm text-red-800">{reminder.cnr_number}</p>
                            <p className="text-xs text-red-700">{reminder.description}</p>
                          </div>
                          <SeverityBadge severity="critical">
                            Overdue
                          </SeverityBadge>
                        </div>
                        <div className="flex items-center justify-between text-sm">
                          <div className="flex items-center">
                            <Calendar className="h-3 w-3 text-red-500 mr-1" />
                            <span className="text-red-700">Was due: {reminder.reminder_date}</span>
                          </div>
                          <Button 
                            size="sm" 
                            variant="outline" 
                            className="border-red-300 text-red-700"
                            onClick={() => handleMarkReminderComplete(index)}
                          >
                            Mark Complete
                          </Button>
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'notes' && (
          <div className="p-6">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold">Case Notes</h3>
              <div className="flex items-center space-x-2">
                <FileText className="h-5 w-5 text-blue-600" />
                <span className="text-sm font-medium">
                  {dashboard.notes_and_reminders.summary.total_notes} notes
                </span>
              </div>
            </div>

            <div className="space-y-4">
              {dashboard.notes_and_reminders.recent_notes?.map((note, index) => (
                <div key={index} className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 transition">
                  <div className="flex items-center justify-between mb-3">
                    <div>
                      <p className="font-medium">{note.cnr_number}</p>
                      <p className="text-sm text-gray-600">
                        Last updated: {note.updated_at || 'N/A'}
                      </p>
                    </div>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => setNoteModal({
                        open: true,
                        cnr: note.cnr_number,
                        notes: '',
                      })}
                    >
                      Edit
                    </Button>
                  </div>
                  <div className="bg-gray-50 p-3 rounded">
                    <p className="text-gray-700 whitespace-pre-wrap">
                      {note.notes_preview}
                    </p>
                  </div>
                  <div className="mt-3 flex justify-end">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => window.open(`/search?type=cnr&q=${note.cnr_number}`, '_blank')}
                    >
                      View Case
                    </Button>
                  </div>
                </div>
              ))}
            </div>

            {dashboard.notes_and_reminders.recent_notes?.length === 0 && (
              <div className="text-center py-12">
                <FileText className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <h4 className="text-lg font-semibold mb-2">No Notes Yet</h4>
                <p className="text-gray-600 mb-6">
                  Add notes to your cases to keep track of important information.
                </p>
                <Button
                  variant="primary"
                  onClick={() => setNoteModal({ open: true, cnr: '', notes: '' })}
                  className="flex items-center space-x-2 mx-auto"
                >
                  <Plus className="h-4 w-4" />
                  <span>Add Your First Note</span>
                </Button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Add Note Modal */}
      {noteModal.open && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl p-6 w-full max-w-md">
            <h3 className="text-xl font-semibold mb-4">
              {noteModal.cnr ? `Add Note for ${noteModal.cnr}` : 'Add Case Note'}
            </h3>
            <div className="space-y-4">
              {!noteModal.cnr && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    CNR Number
                  </label>
                  <input
                    type="text"
                    value={noteModal.cnr}
                    onChange={(e) => setNoteModal({ ...noteModal, cnr: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="Enter CNR"
                  />
                </div>
              )}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Notes
                </label>
                <textarea
                  value={noteModal.notes}
                  onChange={(e) => setNoteModal({ ...noteModal, notes: e.target.value })}
                  rows={6}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Enter your notes here..."
                />
              </div>
            </div>
            <div className="flex justify-end space-x-3 mt-6">
              <Button
                variant="outline"
                onClick={() => setNoteModal({ open: false, cnr: '', notes: '' })}
              >
                Cancel
              </Button>
              <Button
                variant="primary"
                onClick={handleCreateNote}
                disabled={!noteModal.cnr || !noteModal.notes}
              >
                Save Note
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Add Reminder Modal */}
      {reminderModal.open && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl p-6 w-full max-w-md">
            <h3 className="text-xl font-semibold mb-4">Set Reminder</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  CNR Number
                </label>
                <input
                  type="text"
                  value={reminderModal.cnr}
                  onChange={(e) => setReminderModal({ ...reminderModal, cnr: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Enter CNR"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Reminder Date
                </label>
                <input
                  type="date"
                  value={reminderModal.date}
                  onChange={(e) => setReminderModal({ ...reminderModal, date: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  min={new Date().toISOString().split('T')[0]}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Description
                </label>
                <textarea
                  value={reminderModal.description}
                  onChange={(e) => setReminderModal({ ...reminderModal, description: e.target.value })}
                  rows={3}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Enter reminder description..."
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Priority
                </label>
                <select
                  value={reminderModal.priority}
                  onChange={(e) => setReminderModal({ ...reminderModal, priority: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                </select>
              </div>
            </div>
            <div className="flex justify-end space-x-3 mt-6">
              <Button
                variant="outline"
                onClick={() => setReminderModal({ open: false, cnr: '', date: '', description: '', priority: 'medium' })}
              >
                Cancel
              </Button>
              <Button
                variant="primary"
                onClick={handleCreateReminder}
                disabled={!reminderModal.cnr || !reminderModal.date || !reminderModal.description}
              >
                Set Reminder
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
