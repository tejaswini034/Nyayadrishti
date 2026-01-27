'use client';

import { useState, useEffect } from 'react';
import { api } from '@/lib/api';
import Button from '@/components/common/Button';
import SeverityBadge from '@/components/common/SeverityBadge';
import { 
  AlertTriangle, 
  Clock, 
  Calendar, 
  RefreshCw,
  TrendingUp,
  FileWarning,
  Filter
} from 'lucide-react';

interface Anomaly {
  type: string;
  cnr_number?: string;
  severity: string;
  reason: string;
  metrics: Record<string, any>;
  recommended_action: string;
}

export default function AnomalyDetectionPage() {
  const [anomalies, setAnomalies] = useState<Anomaly[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAll, setShowAll] = useState(false);
  const [filters, setFilters] = useState({
    pendingDaysThreshold: 365,
    inactivityDays: 120,
    limit: 100,
  });
  const [pendingDaysInput, setPendingDaysInput] = useState(filters.pendingDaysThreshold.toString());
  const [inactivityDaysInput, setInactivityDaysInput] = useState(filters.inactivityDays.toString());
  const [limitInput, setLimitInput] = useState(filters.limit.toString());

  useEffect(() => {
    setPendingDaysInput(filters.pendingDaysThreshold.toString());
    setInactivityDaysInput(filters.inactivityDays.toString());
    setLimitInput(filters.limit.toString());
  }, [filters]);

  useEffect(() => {
    fetchAnomalies();
  }, [filters]);

  const fetchAnomalies = async () => {
    setLoading(true);
    try {
      const data = await api.anomalies.detect(
        filters.pendingDaysThreshold,
        filters.inactivityDays,
        filters.limit
      );
      setAnomalies(data.anomalies || []);
    } catch (error) {
      console.error('Failed to fetch anomalies:', error);
      setAnomalies([]);
    } finally {
      setLoading(false);
    }
  };

  const getAnomalyIcon = (type: string) => {
    switch (type) {
      case 'long_pending':
        return Clock;
      case 'long_inactivity':
        return Calendar;
      case 'stage_stagnation':
        return TrendingUp;
      case 'reopened_case':
        return FileWarning;
      default:
        return AlertTriangle;
    }
  };

  const getAnomalyColor = (type: string) => {
    switch (type) {
      case 'long_pending':
        return 'bg-red-50 border-red-200';
      case 'long_inactivity':
        return 'bg-orange-50 border-orange-200';
      case 'stage_stagnation':
        return 'bg-blue-50 border-blue-200';
      case 'reopened_case':
        return 'bg-purple-50 border-purple-200';
      default:
        return 'bg-gray-50 border-gray-200';
    }
  };

  const groupAnomaliesByType = () => {
    const grouped: Record<string, Anomaly[]> = {};
    anomalies.forEach(anomaly => {
      if (!grouped[anomaly.type]) {
        grouped[anomaly.type] = [];
      }
      grouped[anomaly.type].push(anomaly);
    });
    return grouped;
  };

  const groupedAnomalies = groupAnomaliesByType();

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center space-x-3 mb-2">
          <AlertTriangle className="h-8 w-8 text-amber-600" />
          <h1 className="text-3xl font-bold text-[#0f172a]">Anomaly Detection</h1>
        </div>
        <p className="text-gray-600">Identify unusual case durations, patterns, and procedural anomalies</p>
      </div>

      {/* Filters */}
      <div className="mb-8 p-6 bg-white rounded-2xl border border-gray-200 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-2">
            <Filter className="h-5 w-5 text-gray-500" />
            <h2 className="text-lg font-semibold">Detection Parameters</h2>
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={fetchAnomalies}
            disabled={loading}
            className="flex items-center space-x-2"
          >
            <RefreshCw className="h-4 w-4" />
            <span>Refresh</span>
          </Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Long Pending Days
            </label>
            <input
              type="number"
              value={pendingDaysInput}
              onChange={(e) => setPendingDaysInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  const val = parseInt(pendingDaysInput);
                  if (!isNaN(val) && val > 0) {
                    setFilters({ ...filters, pendingDaysThreshold: val });
                  }
                }
              }}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              min="1"
              disabled={loading}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Inactivity Days
            </label>
            <input
              type="number"
              value={inactivityDaysInput}
              onChange={(e) => setInactivityDaysInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  const val = parseInt(inactivityDaysInput);
                  if (!isNaN(val) && val > 0) {
                    setFilters({ ...filters, inactivityDays: val });
                  }
                }
              }}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              min="1"
              disabled={loading}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Limit Results
            </label>
            <input
              type="number"
              value={limitInput}
              onChange={(e) => setLimitInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  const val = parseInt(limitInput);
                  if (!isNaN(val) && val >= 1) {
                    setFilters({ ...filters, limit: val });
                  }
                }
              }}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              min="1"
              disabled={loading}
            />
          </div>
        </div>
      </div>

      {/* Loading State */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#0f172a]"></div>
        </div>
      ) : anomalies.length === 0 ? (
        <div className="bg-white rounded-2xl border border-gray-200 shadow-sm p-8 text-center">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-green-100 rounded-full mb-4">
            <AlertTriangle className="h-8 w-8 text-green-600" />
          </div>
          <h3 className="text-xl font-semibold mb-2">No Anomalies Detected</h3>
          <p className="text-gray-600">
            All systems are operating within expected parameters. Adjust filters to detect different types of anomalies.
          </p>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Summary Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Total Anomalies</p>
                  <p className="text-3xl font-bold">{anomalies.length}</p>
                </div>
                <AlertTriangle className="h-8 w-8 text-amber-600" />
              </div>
            </div>
            <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Critical</p>
                  <p className="text-3xl font-bold text-red-600">
                    {anomalies.filter(a => a.severity === 'critical').length}
                  </p>
                </div>
                <AlertTriangle className="h-8 w-8 text-red-600" />
              </div>
            </div>
            <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Types</p>
                  <p className="text-3xl font-bold">{Object.keys(groupedAnomalies).length}</p>
                </div>
                <TrendingUp className="h-8 w-8 text-blue-600" />
              </div>
            </div>
          </div>

          {/* Anomalies by Type */}
          {Object.entries(groupedAnomalies).map(([type, typeAnomalies]) => {
            const Icon = getAnomalyIcon(type);
            return (
              <div key={type} className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
                <div className="p-6 border-b border-gray-200">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <div className={`p-2 rounded-lg ${getAnomalyColor(type).replace('border-', 'bg-').replace('-200', '-100')}`}>
                        <Icon className="h-5 w-5" />
                      </div>
                      <div>
                        <h3 className="text-lg font-semibold capitalize">
                          {type.replace('_', ' ')}
                        </h3>
                        <p className="text-sm text-gray-600">
                          {typeAnomalies.length} {typeAnomalies.length === 1 ? 'case' : 'cases'} detected
                        </p>
                      </div>
                    </div>
                    <SeverityBadge severity={typeAnomalies[0].severity as any}>
                      {typeAnomalies[0].severity}
                    </SeverityBadge>
                  </div>
                </div>
                <div className="p-6">
                  <div className="space-y-4">
                    {typeAnomalies.slice(0, showAll ? typeAnomalies.length : 10).map((anomaly, index) => (
                      <div key={index} className={`p-4 rounded-lg border ${getAnomalyColor(type)}`}>
                        <div className="flex items-start justify-between mb-3">
                          <div>
                            {anomaly.cnr_number && (
                              <p className="font-medium text-sm mb-1">
                                CNR: {anomaly.cnr_number}
                              </p>
                            )}
                            <p className="text-gray-700">{anomaly.reason}</p>
                          </div>
                          <SeverityBadge severity={anomaly.severity as any}>
                            {anomaly.severity}
                          </SeverityBadge>
                        </div>
                        <div className="grid grid-cols-2 gap-4 text-sm mb-3">
                          <div className="d-flex">
                            {Object.entries(anomaly.metrics).map(([key, value]) => (
                              <div key={key} className="flex justify-left">
                                <span className="text-gray-600 capitalize">{key.replace('_', ' ')} :</span>
                                <span className="font-medium">{value}</span>
                              </div>
                            ))}
                          </div>
                        <div className="flex items-center justify-end">
                          {anomaly.cnr_number && (
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() => window.open(`/search?type=cnr&q=${anomaly.cnr_number}`, '_blank')}
                            >
                              View Case
                            </Button>
                          )}
                        </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
      {anomalies.length > 10 && (
        <div className="flex justify-center mt-8">
          <Button
            variant="outline"
            onClick={() => setShowAll(!showAll)}
          >
            {showAll ? 'Show Less' : 'View All'}
          </Button>
        </div>
      )}
    </div>
  );
}