'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { api } from '@/lib/api';
import StatCard from '@/components/common/StatCard';
import Button from '@/components/common/Button';
import SeverityBadge from '@/components/common/SeverityBadge';
import { 
  Scale, 
  TrendingUp, 
  Clock, 
  Calendar,
  AlertTriangle,
  FileText,
  Users,
  CheckCircle,
  Filter 
} from 'lucide-react';

interface JudgeDashboardData {
  judge_profile: any;
  analytics_tab: any;
  case_management_tab: any;
  alerts_tab: any;
}

export default function JudgeDashboardPage() {
  const router = useRouter();
  const { user, token, isAuthenticated } = useAuth();
  const [dashboard, setDashboard] = useState<JudgeDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('analytics');
  const [scheduleModal, setScheduleModal] = useState({
    open: false,
    cnr: '',
    date: '',
    purpose: 'Regular Hearing',
  });

  // Stage filter state
  const [selectedStages, setSelectedStages] = useState<string[]>([]);

  useEffect(() => {
    if (!isAuthenticated || user?.role !== 'judge') {
      router.push('/login');
      return;
    }
    fetchDashboard();
  }, [isAuthenticated, user, router]);

  const fetchDashboard = async () => {
    if (!token) return;
    
    setLoading(true);
    try {
      const data = await api.judges.getDashboard(token);
      setDashboard(data);
    } catch (error) {
      console.error('Failed to fetch dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleScheduleHearing = async () => {
    if (!token || !scheduleModal.cnr || !scheduleModal.date) return;

    try {
      await api.judges.scheduleHearing(
        scheduleModal.cnr,
        scheduleModal.date,
        scheduleModal.purpose,
        30,
        token
      );
      setScheduleModal({ open: false, cnr: '', date: '', purpose: 'Regular Hearing' });
      fetchDashboard(); // Refresh data
    } catch (error) {
      console.error('Failed to schedule hearing:', error);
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
          <AlertTriangle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-xl font-semibold mb-2">No Dashboard Data</h3>
          <p className="text-gray-600 mb-6">Unable to load judge dashboard data.</p>
          <Button variant="primary" onClick={fetchDashboard}>
            Retry
          </Button>
        </div>
      </div>
    );
  }

  const stats = [
    {
      title: 'Cases Disposed',
      value: dashboard.analytics_tab.metrics.cases_disposed?.toLocaleString() || '0',
      icon: CheckCircle,
      trend: 'up',
    },
    {
      title: 'Pending Cases',
      value: dashboard.analytics_tab.metrics.pending_cases?.toLocaleString() || '0',
      icon: FileText,
    },
    {
      title: 'Clearance Rate',
      value: `${dashboard.analytics_tab.metrics.clearance_rate?.toFixed(1) || '0'}%`,
      icon: TrendingUp,
      trend: 'up',
    },
    {
      title: 'Avg Disposal Days',
      value: dashboard.analytics_tab.metrics.avg_disposal_days?.toFixed(1) || '0',
      icon: Clock,
      description: 'Average across disposed cases',
    },
  ];

  const tabs = [
    { id: 'analytics', label: 'Analytics', icon: TrendingUp },
    { id: 'cases', label: 'Case Management', icon: FileText },
    { id: 'alerts', label: 'Alerts', icon: AlertTriangle },
    { id: 'calendar', label: 'Calendar', icon: Calendar },
  ];

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <div>
            <div className="flex items-center space-x-3 mb-2">
              <Scale className="h-8 w-8 text-blue-600" />
              <div>
                <h1 className="text-3xl font-bold text-[#0f172a]">Judge Dashboard</h1>
                <p className="text-gray-600">Welcome, {dashboard.judge_profile.name}</p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">
                {dashboard.judge_profile.court}
              </span>
              <span className="text-sm text-gray-600">
                {dashboard.judge_profile.specialization}
              </span>
            </div>
          </div>
          <Button
            variant="primary"
            onClick={() => setScheduleModal({ ...scheduleModal, open: true })}
            className="flex items-center space-x-2"
          >
            <Calendar className="h-4 w-4" />
            <span>Schedule Hearing</span>
          </Button>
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
        {activeTab === 'analytics' && (
          <div className="p-6">
            <div className="mb-6">
              <h3 className="text-xl font-semibold mb-4">Performance Analytics</h3>
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-600 mb-1">Efficiency Score</p>
                  <p className="text-3xl font-bold">
                    {dashboard.analytics_tab.metrics.efficiency_score?.toFixed(1) || '0'}
                  </p>
                  <p className="text-sm text-gray-600 mt-1">
                    Rank: {dashboard.analytics_tab.summary.efficiency_rank}
                  </p>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-600 mb-1">Total Cases Handled</p>
                  <p className="text-3xl font-bold">
                    {dashboard.analytics_tab.summary.total_cases_handled?.toLocaleString()}
                  </p>
                  <p className="text-sm text-gray-600 mt-1">Since appointment</p>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-600 mb-1">Stage Distribution</p>
                  <div className="space-y-2 mt-3">
                    {Object.entries(dashboard.analytics_tab.stage_distribution || {})
                      .slice(0, 3)
                      .map(([stage, count]: [string, any]) => (
                        <div key={stage} className="flex justify-between text-sm">
                          <span>{stage}</span>
                          <span className="font-medium">{count}</span>
                        </div>
                      ))}
                  </div>
                </div>
              </div>
            </div>

            {/* Disposal Trend */}
            <div>
              <h4 className="font-semibold mb-4">Disposal Trend by Year</h4>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead>
                    <tr>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Year
                      </th>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Cases Disposed
                      </th>
                      {/*<th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Trend
                      </th>*/}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-200">
                    {dashboard.analytics_tab.disposal_trend?.map((trend: any, index: number) => (
                      <tr key={index}>
                        <td className="px-4 py-3 whitespace-nowrap font-medium">
                          {trend.year}
                        </td>
                        <td className="px-4 py-3 whitespace-nowrap">
                          {trend.cases_disposed}
                        </td>
                        {/*<td className="px-4 py-3 whitespace-nowrap">
                          <div className="flex items-center">
                            <div className="w-24 h-2 bg-gray-200 rounded-full overflow-hidden">
                              <div 
                                className="h-full bg-blue-600" 
                                style={{ 
                                  width: `${(trend.cases_disposed / Math.max(...dashboard.analytics_tab.disposal_trend.map((t: any) => t.cases_disposed)) * 100)}%` 
                                }}
                              ></div>
                            </div>
                          </div>
                        </td>*/}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'cases' && (
          <div className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xl font-semibold">Case Management</h3>
              <div className="flex items-center space-x-2">
                <Filter className="h-4 w-4 text-gray-500" />
                <span className="text-sm text-gray-600">
                  {dashboard.case_management_tab.total_pending} pending cases
                </span>
              </div>
            </div>

            {/* Stage Filter */}
            <div className="mb-4 flex flex-wrap items-center gap-2">
              <label className="text-sm font-medium mr-2">Filter by Stage:</label>
              {Array.from(new Set(dashboard.case_management_tab.cases?.map((c: any) => c.current_stage) || [])).map(
                  (stage: unknown) => (
                  <label key={stage as string} className="flex items-center space-x-1 text-sm">
                    <input
                      type="checkbox"
                      value={stage as string}
                      checked={selectedStages.includes(stage as string)}
                      onChange={(e) => {
                        const checked = e.target.checked;
                        setSelectedStages((prev: string[]) =>
                          checked ? [...prev, stage as string] : prev.filter((s) => s !== (stage as string))
                        );
                      }}
                      className="h-4 w-4 text-blue-600 border-gray-300 rounded"
                    />
                    <span>{stage as string}</span>
                  </label>
                )
              )}
            </div>

            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead>
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">CNR</th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Stage</th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Days Pending</th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Next Hearing</th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Co-Judges</th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {dashboard.case_management_tab.cases
                    ?.filter((caseItem: any) =>
                      selectedStages.length === 0 || selectedStages.includes(caseItem.current_stage)
                    )
                    .map((caseItem: any, index: number) => (
                      <tr key={index} className="hover:bg-gray-50">
                        <td className="px-4 py-3 whitespace-nowrap">{caseItem.cnr_number}</td>
                        <td className="px-4 py-3 whitespace-nowrap">
                          <SeverityBadge
                            severity={
                              caseItem.days_pending > 365
                                ? 'critical'
                                : caseItem.days_pending > 180
                                ? 'high'
                                : caseItem.days_pending > 90
                                ? 'medium'
                                : 'low'
                            }
                          >
                            {caseItem.current_stage}
                          </SeverityBadge>
                        </td>
                        <td className="px-4 py-3 whitespace-nowrap">
                          <div className="flex items-center">
                            <Clock className="h-4 w-4 text-gray-400 mr-1" />
                            <span>{caseItem.days_pending} days</span>
                          </div>
                        </td>
                        <td className="px-4 py-3 whitespace-nowrap">
                          {caseItem.next_hearing_date ? (
                            <div className="flex items-center">
                              <Calendar className="h-4 w-4 text-gray-400 mr-1" />
                              <span>{new Date(caseItem.next_hearing_date).toLocaleDateString()}</span>
                            </div>
                          ) : (
                            <span className="text-gray-400">Not scheduled</span>
                          )}
                        </td>
                        <td className="px-4 py-3 whitespace-nowrap">
                          <div className="flex flex-wrap gap-1">
                            {caseItem.co_judges?.slice(0, 2).map((judge: string, idx: number) => (
                              <span key={idx} className="text-xs bg-gray-100 px-2 py-1 rounded">
                                {judge.split(' ')[0]}
                              </span>
                            ))}
                          </div>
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
                              onClick={() =>
                                setScheduleModal({
                                  open: true,
                                  cnr: caseItem.cnr_number,
                                  date: '',
                                  purpose: 'Regular Hearing',
                                })
                              }
                            >
                              Schedule
                            </Button>
                          </div>
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>

            {/* Stage Summary */}
            <div className="mt-8 p-4 bg-gray-50 rounded-lg">
              <h4 className="font-semibold mb-3">Summary by Stage</h4>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {Object.entries(dashboard.case_management_tab.summary_by_stage || {}).map(
                  ([stage, count]: [string, any]) => (
                    <div key={stage} className="text-center">
                      <p className="text-2xl font-bold">{count}</p>
                      <p className="text-sm text-gray-600">{stage}</p>
                    </div>
                  )
                )}
              </div>
            </div>
          </div>
      )}

        {activeTab === 'alerts' && (() => {
          const allCases = dashboard.case_management_tab.cases ?? [];

          // Critical: > 365 days pending
          const criticalAlerts = allCases
            .filter((c: any) => c.days_pending > 365)
            .sort((a: any, b: any) => a.days_pending - b.days_pending);

          // Recent: Arguments stage
          const recentAlerts = allCases.filter((c: any) => c.current_stage.toLowerCase() === 'arguments');

          // Procedural Suggestions (existing from alerts_tab)
          const proceduralSuggestions = dashboard.alerts_tab?.procedural_suggestions ?? [];

          return (
            <div className="p-6 space-y-6">

              {/* Critical Alerts */}
              {criticalAlerts.length > 0 && (
                <div>
                  <h4 className="font-semibold mb-3 text-red-700">Critical Alerts</h4>
                  <div className="space-y-3">
                    {criticalAlerts.map((c: any) => (
                      <div
                        key={c.cnr_number}
                        className="p-4 bg-red-50 border border-red-200 rounded-lg flex items-center justify-between"
                      >
                        <div>
                          <p className="font-medium text-red-800">{c.cnr_number}</p>
                          <p className="text-red-700 text-sm">{c.current_stage} stage - {c.days_pending} days pending</p>
                        </div>
                        <div className="d-flex">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => window.open(`/search?type=cnr&q=${c.cnr_number}`, '_blank')}
                        >
                          View
                        </Button>
                        <Button
                          size="sm"
                          variant="primary"
                          onClick={() =>
                            setScheduleModal({
                              open: true,
                              cnr: c.cnr_number,
                              date: '',
                              purpose: 'Regular Hearing',
                            })
                          }
                        >
                          Schedule
                        </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}


            </div>
          );
        })()}

      {activeTab === 'calendar' && (
          <div className="p-6">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold">Today's Schedule</h3>
              <div className="flex items-center space-x-2">
                <Calendar className="h-5 w-5 text-blue-600" />
                <span className="text-sm font-medium">
                  {dashboard.alerts_tab.summary.todays_hearings} hearings today
                </span>
              </div>
            </div>

            <div className="space-y-4">
              {/* Today's Hearings */}
              {dashboard.alerts_tab.alerts
                ?.find((a: any) => a.type === 'todays_hearings')?.cases
                ?.map((cnr: string, index: number) => {
                  const caseItem = dashboard.case_management_tab.cases
                    ?.find((c: any) => c.cnr_number === cnr);
                  return caseItem ? (
                    <div key={index} className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 transition">
                      <div className="flex items-center justify-between mb-3">
                        <div>
                          <p className="font-medium">{caseItem.cnr_number}</p>
                          <p className="text-sm text-gray-600">{caseItem.case_number}</p>
                        </div>
                        <div className="text-right">
                          <p className="text-sm text-gray-600">Scheduled for</p>
                          <p className="font-medium">Today</p>
                        </div>
                      </div>
                      <div className="grid grid-cols-2 gap-4 text-sm">
                        <div>
                          <p className="text-gray-600">Stage</p>
                          <p className="font-medium">{caseItem.current_stage}</p>
                        </div>
                        <div>
                          <p className="text-gray-600">Lawyers</p>
                          <p className="font-medium">{caseItem.lawyers?.join(', ') || 'N/A'}</p>
                        </div>
                      </div>
                      <div className="mt-3 flex justify-end space-x-2">
                        <Button size="sm" variant="outline">
                          View Case
                        </Button>
                        <Button size="sm" variant="primary">
                          Start Hearing
                        </Button>
                      </div>
                    </div>
                  ) : null;
                })}
            </div>

            {/* Upcoming Hearings */}
            <div className="mt-8">
              <h4 className="font-semibold mb-4">Upcoming Hearings</h4>
              <div className="space-y-3">
                {dashboard.case_management_tab.cases
                  ?.filter((c: any) => c.next_hearing_date && 
                    new Date(c.next_hearing_date) > new Date())
                  .slice(0, 5)
                  .map((caseItem: any, index: number) => (
                    <div key={index} className="p-3 border border-gray-200 rounded-lg">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="font-medium text-sm">{caseItem.cnr_number}</p>
                          <p className="text-xs text-gray-600">{caseItem.current_stage}</p>
                        </div>
                        <div className="text-right">
                          <p className="text-sm font-medium">
                            {new Date(caseItem.next_hearing_date).toLocaleDateString()}
                          </p>
                          <p className="text-xs text-gray-600">
                            {Math.ceil((new Date(caseItem.next_hearing_date).getTime() - Date.now()) / (1000 * 60 * 60 * 24))} days
                          </p>
                        </div>
                      </div>
                    </div>
                  ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Schedule Hearing Modal */}
      {scheduleModal.open && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl p-6 w-full max-w-md">
            <h3 className="text-xl font-semibold mb-4">Schedule Hearing</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  CNR Number
                </label>
                <input
                  type="text"
                  value={scheduleModal.cnr}
                  onChange={(e) => setScheduleModal({ ...scheduleModal, cnr: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Enter CNR"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Hearing Date
                </label>
                <input
                  type="date"
                  value={scheduleModal.date}
                  onChange={(e) => setScheduleModal({ ...scheduleModal, date: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  min={new Date().toISOString().split('T')[0]}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Purpose
                </label>
                <select
                  value={scheduleModal.purpose}
                  onChange={(e) => setScheduleModal({ ...scheduleModal, purpose: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option>Regular Hearing</option>
                  <option>Evidence Hearing</option>
                  <option>Argument Hearing</option>
                  <option>Judgment Hearing</option>
                </select>
              </div>
            </div>
            <div className="flex justify-end space-x-3 mt-6">
              <Button
                variant="outline"
                onClick={() => setScheduleModal({ ...scheduleModal, open: false })}
              >
                Cancel
              </Button>
              <Button
                variant="primary"
                onClick={handleScheduleHearing}
                disabled={!scheduleModal.cnr || !scheduleModal.date}
              >
                Schedule
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}