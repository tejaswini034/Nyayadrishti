'use client';

import { useState, useEffect, useRef } from 'react';
import { api } from '@/lib/api';
import StatCard from '@/components/common/StatCard';
import Button from '@/components/common/Button';
import SeverityBadge from '@/components/common/SeverityBadge';

import { 
  BarChart3, 
  TrendingUp, 
  Clock, 
  FileText,
  Calendar,
  Users,
  Filter,
  Network,
  AlertTriangle
} from 'lucide-react';

interface AnalyticsData {
  summary?: any;
  funnel?: any;
  courtPerformance?: any;
  filingVsDisposal?: any;
  sankey?: any;
  stageDuration?: any;
}

// Line chart component for Filing vs Disposal
function FilingVsDisposalChart({ data }: { data: any }) {
  const containerRef = useRef<HTMLDivElement>(null);

  const [hoveredPoint, setHoveredPoint] = useState<{
    x: number;
    y: number;
    year: number;
    avg: number;
  } | null>(null);

  const [chartPadding, setChartPadding] = useState({
    left: 8,
    right: 92,
    top: 8,
    bottom: 88,
  });

  if (!data || !data.trend || data.trend.length === 0) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-500">
        No data available for filing vs disposal trend
      </div>
    );
  }

  /* -----------------------------
     DATA PREP
  ----------------------------- */
  const years = data.trend.map((t: any) => t.filing_year);
  const minYear = Math.min(...years);
  const maxYear = Math.max(...years);

  const maxDisposalDays = Math.max(
    ...data.trend.map((t: any) => t.avg_disposal_days)
  );
  const minDisposalDays = Math.min(
    ...data.trend.map((t: any) => t.avg_disposal_days)
  );

  /* -----------------------------
     RESPONSIVE PADDING
  ----------------------------- */
  useEffect(() => {
    if (!containerRef.current) return;

    const width = containerRef.current.offsetWidth;
    const paddingPct = width < 640 ? 10 : 8;

    setChartPadding({
      left: paddingPct,
      right: 100 - paddingPct,
      top: paddingPct,
      bottom: 100 - paddingPct - 4, // room for x-axis labels
    });
  }, []);

  /* -----------------------------
     SCALES (SINGLE SOURCE OF TRUTH)
  ----------------------------- */
  const getX = (year: number) =>
    chartPadding.left +
    ((year - minYear) / (maxYear - minYear || 1)) *
      (chartPadding.right - chartPadding.left);

  const getY = (value: number) =>
    chartPadding.bottom -
    ((value - minDisposalDays) /
      (maxDisposalDays - minDisposalDays || 1)) *
      (chartPadding.bottom - chartPadding.top);

  return (
    <div className="w-full">
      <div className="relative h-64 mt-8">
        {/* Y-axis labels */}
        <div className="absolute left-0 top-0 bottom-0 w-12 flex flex-col justify-between text-xs text-gray-500">
          <span>{Math.ceil(maxDisposalDays)} days</span>
          <span>{Math.floor((maxDisposalDays + minDisposalDays) / 2)} days</span>
          <span>{Math.floor(minDisposalDays)} days</span>
        </div>

        <div ref={containerRef} className="relative w-full h-full">
          {/* Grid lines */}
          <div className="absolute inset-0 flex flex-col justify-between">
            {[0, 0.5, 1].map((_, i) => (
              <div key={i} className="border-t border-gray-200" />
            ))}
          </div>

          {/* SVG CHART */}
          <svg
            className="absolute inset-0 w-full h-full overflow-visible"
            viewBox="0 0 100 100"
            preserveAspectRatio="xMidYMid meet"
          >
            {/* Line */}
            <polyline
              fill="none"
              stroke="#3B82F6"
              strokeWidth="2"
              points={data.trend
                .map((t: any) => `${getX(t.filing_year)},${getY(t.avg_disposal_days)}`)
                .join(" ")}
            />

            {/* Points */}
            {data.trend.map((t: any, i: number) => {
              const x = getX(t.filing_year);
              const y = getY(t.avg_disposal_days);

              return (
                <circle
                  key={i}
                  cx={x}
                  cy={y}
                  r="4"
                  fill="#3B82F6"
                  stroke="white"
                  strokeWidth="2"
                  className="cursor-pointer"
                  onMouseEnter={() =>
                    setHoveredPoint({
                      x,
                      y,
                      year: t.filing_year,
                      avg: t.avg_disposal_days,
                    })
                  }
                  onMouseLeave={() => setHoveredPoint(null)}
                />
              );
            })}

            {/* Tooltip */}
            {hoveredPoint && (
              <g
                transform={`translate(${hoveredPoint.x}, ${
                  hoveredPoint.y - 6
                })`}
                pointerEvents="none"
              >
                <rect
                  x="-30"
                  y="-26"
                  width="60"
                  height="20"
                  rx="4"
                  fill="#111827"
                  opacity="0.9"
                />
                <text
                  x="0"
                  y="-12"
                  textAnchor="middle"
                  fontSize="4"
                  fill="white"
                >
                  {hoveredPoint.year}: {hoveredPoint.avg} days
                </text>
              </g>
            )}

            {/* X-axis (SVG ONLY, same coordinate system) */}
            {data.trend.map((t: any, i: number) => {
              const x = getX(t.filing_year);

              return (
                <g
                  key={i}
                  transform={`translate(${x}, ${chartPadding.bottom + 2})`}
                >
                  <line
                    y1="0"
                    y2="3"
                    stroke="#9CA3AF"
                    strokeWidth="0.5"
                  />
                  <text
                    y="8"
                    textAnchor="middle"
                    fontSize="4"
                    fill="#6B7280"
                  >
                    {t.filing_year}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>
      </div>
      {/* Summary */}
<div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
  {/* Trend Summary */}
  <div className="bg-gray-50 p-4 rounded-lg">
    <h4 className="font-semibold mb-2">Trend Summary</h4>
    <div className="space-y-2">
      <div className="flex justify-between">
        <span className="text-gray-600">Years Covered:</span>
        <span className="font-medium">
          {data.summary?.years_covered || data.trend.length}
        </span>
      </div>
      <div className="flex justify-between">
        <span className="text-gray-600">Latest Year:</span>
        <span className="font-medium">
          {data.summary?.latest_year || data.trend.at(-1)?.filing_year}
        </span>
      </div>
      <div className="flex justify-between">
        <span className="text-gray-600">Overall Avg:</span>
        <span className="font-medium">
          {data.summary?.overall_avg_disposal_days?.toFixed(1) ??
            (
              data.trend.reduce(
                (sum: number, t: any) => sum + t.avg_disposal_days,
                0
              ) / data.trend.length
            ).toFixed(1)}{" "}
          days
        </span>
      </div>
    </div>
  </div>

  {/* Year-over-Year Change */}
  <div className="bg-gray-50 p-4 rounded-lg">
    <h4 className="font-semibold mb-2">Year-over-Year Change</h4>

    {data.yoy_change && data.yoy_change.length > 0 ? (
      <div className="space-y-1">
        {data.yoy_change.slice(-3).map((change: any, i: number) => (
          <div key={i} className="flex justify-between items-center">
            <span className="text-sm text-gray-600">
              {change.from_year} → {change.to_year}
            </span>
            <span
              className={`text-sm font-medium ${
                change.direction === "increase"
                  ? "text-red-600"
                  : "text-green-600"
              }`}
            >
              {change.change_pct
                ? `${change.change_pct.toFixed(1)}%`
                : "N/A"}
            </span>
          </div>
        ))}
      </div>
    ) : (
      <p className="text-gray-500 text-sm">
        No year-over-year data available
      </p>
    )}
  </div>
</div>
{/* Data table */}
<div className="mt-6 overflow-x-auto">
  <table className="min-w-full divide-y divide-gray-200">
    <thead>
      <tr>
        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">
          Filing Year
        </th>
        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">
          Avg Disposal Days
        </th>
        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">
          Disposed Cases
        </th>
      </tr>
    </thead>
    <tbody className="divide-y divide-gray-200">
      {data.trend.map((t: any, i: number) => (
        <tr key={i}>
          <td className="px-4 py-2 text-sm font-medium">
            {t.filing_year}
          </td>
          <td className="px-4 py-2 text-sm">
            {t.avg_disposal_days.toFixed(1)} days
          </td>
          <td className="px-4 py-2 text-sm">
            {t.disposed_cases ?? "—"}
          </td>

        </tr>
      ))}
    </tbody>
  </table>
</div>

    </div>
  );
}
// Stage Duration Analysis Component
function StageDurationAnalysis({ data }: { data: any }) {
  if (!data || !data.stages || data.stages.length === 0) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-500">
        No stage duration data available
      </div>
    );
  }

  // Sort by days in stage (descending)
  const sortedStages = [...data.stages].sort((a, b) => 
    b.estimated_avg_days_in_stage - a.estimated_avg_days_in_stage
  );

  const maxDays = Math.max(...sortedStages.map(s => s.estimated_avg_days_in_stage));
  const totalHearings = sortedStages.reduce((sum, stage) => sum + (stage.hearing_count || 0), 0);

  return (
    <div className="w-full">
      <div className="mb-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h4 className="font-semibold text-lg">Stage Duration Analysis</h4>
            <p className="text-gray-600 text-sm">{data.note}</p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-600">Total Hearings Analyzed</p>
            <p className="text-2xl font-bold">{totalHearings.toLocaleString()}</p>
          </div>
        </div>

        {/* Summary Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="bg-blue-50 p-4 rounded-lg">
            <p className="text-sm text-blue-700">Longest Stage</p>
            <p className="text-xl font-bold text-blue-800">
              {sortedStages[0]?.stage || 'N/A'}
            </p>
            <p className="text-sm text-blue-700">
              {sortedStages[0]?.estimated_avg_days_in_stage?.toFixed(1) || 0} days
            </p>
          </div>
          <div className="bg-green-50 p-4 rounded-lg">
            <p className="text-sm text-green-700">Shortest Stage</p>
            <p className="text-xl font-bold text-green-800">
              {sortedStages[sortedStages.length - 1]?.stage || 'N/A'}
            </p>
            <p className="text-sm text-green-700">
              {sortedStages[sortedStages.length - 1]?.estimated_avg_days_in_stage?.toFixed(1) || 0} days
            </p>
          </div>
          <div className="bg-amber-50 p-4 rounded-lg">
            <p className="text-sm text-amber-700">Avg Across Stages</p>
            <p className="text-xl font-bold text-amber-800">
              {Math.round(sortedStages.reduce((sum, s) => sum + s.estimated_avg_days_in_stage, 0) / sortedStages.length)} days
            </p>
          </div>
          <div className="bg-purple-50 p-4 rounded-lg">
            <p className="text-sm text-purple-700">Stages Analyzed</p>
            <p className="text-xl font-bold text-purple-800">
              {sortedStages.length}
            </p>
          </div>
        </div>

        {/* Stage Duration Bars */}
        <div className="space-y-6">
          {sortedStages.map((stage: any, index: number) => {
            const percentage = (stage.estimated_avg_days_in_stage / maxDays) * 100;
            const severityColors = {
              critical: 'bg-red-500',
              high: 'bg-orange-500',
              medium: 'bg-amber-500',
              low: 'bg-green-500'
            };

            return (
              <div key={index} className="p-4 border border-gray-200 rounded-lg">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center space-x-3">
                    <div className="w-32">
                      <p className="font-medium">{stage.stage}</p>
                      <p className="text-sm text-gray-600">
                        {stage.hearing_count?.toLocaleString()} hearings
                      </p>
                    </div>
                    <SeverityBadge severity={stage.severity}>
                      {stage.severity}
                    </SeverityBadge>
                  </div>
                  <div className="text-right">
                    <p className="text-xl font-bold">
                      {stage.estimated_avg_days_in_stage?.toFixed(1)} days
                    </p>
                    <p className="text-sm text-gray-600">Avg duration</p>
                  </div>
                </div>

                {/* Duration Bar */}
                <div className="relative h-4 bg-gray-200 rounded-full overflow-hidden">
                  <div 
                    className={`h-full ${severityColors[stage.severity as keyof typeof severityColors] || 'bg-blue-500'}`}
                    style={{ width: `${percentage}%` }}
                  ></div>
                  {/* Days markers */}
                  <div className="absolute inset-0 flex justify-between px-2">
                    {[0, 25, 50, 75, 100].map((pos) => (
                      <div 
                        key={pos}
                        className="h-4 w-px bg-gray-300"
                        style={{ left: `${pos}%` }}
                      ></div>
                    ))}
                  </div>
                </div>

                {/* Scale labels */}
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>0 days</span>
                  <span>{Math.round(maxDays * 0.25)} days</span>
                  <span>{Math.round(maxDays * 0.5)} days</span>
                  <span>{Math.round(maxDays * 0.75)} days</span>
                  <span>{Math.round(maxDays)} days</span>
                </div>

                {/* Additional Info */}
                <div className="mt-3 flex items-center justify-between text-sm">
                  <span className="text-gray-600">
                    ~{Math.round(stage.estimated_avg_days_in_stage / 30)} months
                  </span>
                  <span className={`font-medium ${
                    stage.severity === 'critical' ? 'text-red-600' :
                    stage.severity === 'high' ? 'text-orange-600' :
                    stage.severity === 'medium' ? 'text-amber-600' : 'text-green-600'
                  }`}>
                    {stage.severity === 'critical' ? 'Critical bottleneck' :
                     stage.severity === 'high' ? 'High delay risk' :
                     stage.severity === 'medium' ? 'Moderate delay' : 'Normal duration'}
                  </span>
                </div>
              </div>
            );
          })}
        </div>

        {/* Insights */}
        <div className="mt-8 grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-gray-50 p-4 rounded-lg">
            <h5 className="font-semibold mb-3 flex items-center">
              <AlertTriangle className="h-5 w-5 text-amber-600 mr-2" />
              Critical Insights
            </h5>
            <ul className="space-y-2">
              {sortedStages
                .filter(s => s.severity === 'critical' || s.severity === 'high')
                .map((stage, index) => (
                  <li key={index} className="flex items-start">
                    <div className={`w-2 h-2 rounded-full mt-1.5 mr-2 ${
                      stage.severity === 'critical' ? 'bg-red-500' : 'bg-orange-500'
                    }`}></div>
                    <div>
                      <p className="font-medium">{stage.stage}</p>
                      <p className="text-sm text-gray-600">
                        Average {stage.estimated_avg_days_in_stage?.toFixed(1)} days per case
                      </p>
                    </div>
                  </li>
                ))}
            </ul>
          </div>
        </div>

        {/* Data Table */}
        <div className="mt-8">
          <h5 className="font-semibold mb-4">Detailed Stage Analysis</h5>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead>
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Stage
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Avg Duration (Days)
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Hearing Count
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Severity
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Estimated Months
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Status
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {sortedStages.map((stage: any, index: number) => (
                  <tr key={index} className="hover:bg-gray-50">
                    <td className="px-4 py-3 text-sm font-medium">{stage.stage}</td>
                    <td className="px-4 py-3 text-sm">
                      {stage.estimated_avg_days_in_stage?.toFixed(1)}
                    </td>
                    <td className="px-4 py-3 text-sm">
                      {stage.hearing_count?.toLocaleString()}
                    </td>
                    <td className="px-4 py-3">
                      <SeverityBadge severity={stage.severity}>
                        {stage.severity}
                      </SeverityBadge>
                    </td>
                    <td className="px-4 py-3 text-sm">
                      {Math.round(stage.estimated_avg_days_in_stage / 30)} months
                    </td>
                    <td className="px-4 py-3">
                      <span className={`text-xs px-2 py-1 rounded-full ${
                        stage.severity === 'critical' ? 'bg-red-100 text-red-800' :
                        stage.severity === 'high' ? 'bg-orange-100 text-orange-800' :
                        stage.severity === 'medium' ? 'bg-amber-100 text-amber-800' :
                        'bg-green-100 text-green-800'
                      }`}>
                        {stage.severity === 'critical' ? 'Critical' :
                         stage.severity === 'high' ? 'High Risk' :
                         stage.severity === 'medium' ? 'Monitor' : 'Normal'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsData>({});
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');
  const [filters, setFilters] = useState({
    year: new Date().getFullYear(),
    court: '',
  });

  useEffect(() => {
    fetchData();
  }, [filters]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [summary, funnel, courtPerformance, filingVsDisposal, sankey, stageDuration] = await Promise.all([
        api.analytics.getSummary(),
        api.analytics.getCaseFunnel(filters.year, filters.court),
        api.analytics.getCourtPerformance(filters.year),
        api.analytics.getFilingVsDisposal(filters.court),
        api.analytics.getStageTransitionSankey(filters.year, filters.court),
        api.analytics.getStageDuration(filters.year, filters.court)
      ]);

      setData({
      summary: summary || {},
      funnel: funnel || { stages: [] },
      courtPerformance: courtPerformance || { time_series: [] },
      filingVsDisposal: filingVsDisposal || { trend: [] },
      sankey: sankey || { nodes: [], links: [] },
      stageDuration: stageDuration || { stages: [] },
    });
  } catch (error) {
    console.error('Failed to fetch analytics:', error);
    // Set empty data structure on error
    setData({
      summary: {},
      funnel: { stages: [] },
      courtPerformance: { time_series: [] },
      filingVsDisposal: { trend: [] },
      sankey: { nodes: [], links: [] },
      stageDuration: { stages: [] },
    });
  } finally {
    setLoading(false);
  }
};

  const stats = [
    {
      title: 'Total Cases',
      value: data.summary?.total_cases?.toLocaleString() || '0',
      icon: FileText,
      trend: 'up',
    },
    {
      title: 'Pending Cases',
      value: data.summary?.pending_cases?.toLocaleString() || '0',
      icon: Clock,
      trend: 'down',
    },
    {
      title: 'Disposed Cases',
      value: data.summary?.disposed_cases?.toLocaleString() || '0',
      icon: TrendingUp,
      trend: 'up',
    },
    {
      title: 'Longest Stage',
      value: data.funnel?.stages?.[0]?.stage || 'N/A',
      icon: BarChart3,
      description: data.funnel?.stages?.[0]?.case_count 
        ? `${data.funnel.stages[0].case_count.toLocaleString()} cases` 
        : '',
    }
  ];

  const tabs = [
    { id: 'overview', label: 'Overview', icon: BarChart3 },
    { id: 'funnel', label: 'Case Funnel', icon: TrendingUp },
    { id: 'performance', label: 'Court Performance', icon: Users },
    { id: 'trends', label: 'Trends', icon: Calendar },
  ];

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-[#0f172a] mb-2">Analytics Dashboard</h1>
        <p className="text-gray-600">Visual insights across cases, timelines, and court performance</p>
      </div>

      {/* Filters */}
      <div className="mb-8 p-6 bg-white rounded-2xl border border-gray-200 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-2">
            <Filter className="h-5 w-5 text-gray-500" />
            <h2 className="text-lg font-semibold">Filters</h2>
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={fetchData}
            disabled={loading}
          >
            Refresh
          </Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Year
            </label>
            <select
              value={filters.year}
              onChange={(e) => setFilters({ ...filters, year: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              disabled={loading}
            >
              {[2023, 2022, 2021, 2020, 2019].map((year) => (
                <option key={year} value={year}>
                  {year}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Court
            </label>
            <input
              type="text"
              value={filters.court}
              onChange={(e) => setFilters({ ...filters, court: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Filter by court..."
              disabled={loading}
            />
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
      <div className="bg-white rounded-2xl border border-gray-200 shadow-sm p-6">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#0f172a]"></div>
          </div>
        ) : (
          <>
            {activeTab === 'overview' && (
              <div>
                <h3 className="text-xl font-semibold mb-4">System Overview</h3>
                {data.summary?.bottleneck_stage && (
                  <div className="mb-6 p-4 bg-amber-50 border border-amber-200 rounded-lg">
                    <p className="text-amber-800">
                      <span className="font-semibold">Bottleneck detected:</span> {data.summary.bottleneck_stage} stage 
                      (avg {data.summary.bottleneck_avg_days?.toFixed(1)} days)
                    </p>
                  </div>
                )}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <div>
                    <h4 className="font-medium text-gray-700 mb-3">Case Distribution</h4>
                    <div className="space-y-3">
                      <div>
                        <div className="flex justify-between text-sm mb-1">
                          <span>Pending Cases</span>
                          <span>{data.summary?.pending_cases?.toLocaleString() || '0'}</span>
                        </div>
                        <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                          <div 
                            className="h-full bg-blue-600" 
                            style={{ 
                              width: `${(data.summary?.pending_cases / data.summary?.total_cases * 100) || 0}%` 
                            }}
                          ></div>
                        </div>
                      </div>
                      <div>
                        <div className="flex justify-between text-sm mb-1">
                          <span>Disposed Cases</span>
                          <span>{data.summary?.disposed_cases?.toLocaleString() || '0'}</span>
                        </div>
                        <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                          <div 
                            className="h-full bg-green-600" 
                            style={{ 
                              width: `${(data.summary?.disposed_cases / data.summary?.total_cases * 100) || 0}%` 
                            }}
                          ></div>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div>
                    <h4 className="font-medium text-gray-700 mb-3">Long Pending Cases</h4>
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <p className="text-2xl font-bold text-gray-900">
                        {data.summary?.pending_over_1_year?.toLocaleString() || '0'}
                      </p>
                      <p className="text-sm text-gray-600 mt-1">Cases pending for over 1 year</p>
                      <p className="text-xs text-gray-500 mt-2">
                        {((data.summary?.pending_over_1_year / data.summary?.pending_cases) * 100 || 0).toFixed(1)}% of all pending cases
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'funnel' && data.funnel && (
              <div>
                <h3 className="text-xl font-semibold mb-4">Case Funnel Analysis</h3>
                <div className="mb-6">
                  <p className="text-gray-600 mb-2">
                    Total cases in funnel: {data.funnel.total_cases?.toLocaleString()}
                  </p>
                </div>
                <div className="space-y-4">
                  {data.funnel.stages?.map((stage: any, index: number) => (
                    <div key={index} className="p-4 border border-gray-200 rounded-lg">
                      <div className="flex justify-between items-center mb-2">
                        <span className="font-medium">{stage.stage}</span>
                        <span className="text-lg font-semibold">{stage.case_count?.toLocaleString()}</span>
                      </div>
                      <div className="flex items-center space-x-3">
                        <div className="flex-1 h-3 bg-gray-200 rounded-full overflow-hidden">
                          <div 
                            className="h-full bg-blue-600" 
                            style={{ width: `${stage.percentage}%` }}
                          ></div>
                        </div>
                        <span className="text-sm text-gray-600">{stage.percentage}%</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {activeTab === 'performance' && data.courtPerformance && (
              <div>
                <h3 className="text-xl font-semibold mb-4">Court Performance</h3>
                {data.courtPerformance.summary && (
                  <div className="mb-6 grid grid-cols-1 md:grid-cols-4 gap-4">
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-sm text-gray-600">Cases Filed</p>
                      <p className="text-2xl font-bold">{data.courtPerformance.summary.cases_filed?.toLocaleString()}</p>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-sm text-gray-600">Cases Disposed</p>
                      <p className="text-2xl font-bold">{data.courtPerformance.summary.cases_disposed?.toLocaleString()}</p>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-sm text-gray-600">Clearance Rate</p>
                      <p className="text-2xl font-bold">{data.courtPerformance.summary.clearance_rate?.toFixed(1)}%</p>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg">
                      <p className="text-sm text-gray-600">Avg Disposal Days</p>
                      <p className="text-2xl font-bold">{data.courtPerformance.summary.avg_disposal_days?.toFixed(1)}</p>
                    </div>
                  </div>
                )}
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead>
                      <tr>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Period
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Filed
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Disposed
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Pending
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Clearance Rate
                        </th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {data.courtPerformance.time_series?.map((metric: any, index: number) => (
                        <tr key={index}>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                            {metric.period}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm">
                            {metric.cases_filed?.toLocaleString()}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm">
                            {metric.cases_disposed?.toLocaleString()}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm">
                            {metric.pending_cases?.toLocaleString()}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm">
                            {metric.clearance_rate?.toFixed(1)}%
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {activeTab === 'trends' && data.filingVsDisposal && (
              <div>
                <h3 className="text-xl font-semibold mb-4">Filing Year vs Disposal Time</h3>
                <div className="mb-6">
                  <p className="text-gray-600">
                    Trend analysis showing average disposal days per filing year
                  </p>
                </div>
                <FilingVsDisposalChart data={data.filingVsDisposal} />
              </div>
            )}

            {/*
            {activeTab === 'sankey' && data.sankey && (
              <div>
                <h3 className="text-xl font-semibold mb-4">Stage Transition Sankey Diagram</h3>
                <div className="mb-6">
                  <p className="text-gray-600">
                    Visual representation of case transitions between different stages
                  </p>
                </div>
                <SankeyDiagram data={data.sankey} />
              </div>
            )}
          */}

            {activeTab === 'duration' && data.stageDuration && (
              <div>
                <h3 className="text-xl font-semibold mb-4">Stage Duration Analysis</h3>
                <div className="mb-6">
                  <p className="text-gray-600">
                    Analysis of average time spent in each case stage
                  </p>
                </div>
                <StageDurationAnalysis data={data.stageDuration} />
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}