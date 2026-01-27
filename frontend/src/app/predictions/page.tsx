'use client';

import { useState, useEffect } from 'react';
import { predictionsAPI } from '@/lib/api';
import Button from '@/components/common/Button';
import SeverityBadge from '@/components/common/SeverityBadge';
import { NextHearingPrediction } from '@/lib/types';
import { 
  BrainCircuit, 
  TrendingUp, 
  Clock, 
  AlertTriangle,
  Search,
  BarChart3,
  Target,
  Filter,
  Calendar,
  Scale,
  User,
  TrendingDown
} from 'lucide-react';

interface Prediction {
  cnr_number: string;
  current_stage: string;
  predicted_disposal_days: number;
  confidence: number;
  factors_applied: {
    stage_historical_days: number;
    judge_efficiency_factor: number;
    complexity_factor: number;
    hearing_frequency_factor: number;
    urgency_factor: number;
    seasonal_factor: number;
  };
  recommendation: string;
}

interface BottleneckRisk {
  stage: string;
  pending_cases: number;
  avg_days_pending: number;
  historical_avg_disposal: number | null;
  high_urgency_cases: string;
  reopened_cases: string;
  risk_score: number;
  risk_level: string;
  recommended_actions: string[];
}

export default function PredictionsPage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [prediction, setPrediction] = useState<Prediction | null>(null);
  const [nextHearing, setNextHearing] = useState<NextHearingPrediction | null>(null);
  const [bottlenecks, setBottlenecks] = useState<BottleneckRisk[]>([]);
  const [loading, setLoading] = useState({
    prediction: false,
    bottlenecks: false,
    nextHearing: false,
  });
  const [thresholdDays, setThresholdDays] = useState(180);
  const [error, setError] = useState<string | null>(null);


  const fetchPrediction = async () => {
    if (!searchQuery.trim()) return;
    
    setError(null);
    setPrediction(null);
    setNextHearing(null);
    
    setLoading({ ...loading, prediction: true });
    try {
      const data = await predictionsAPI.predictDisposalTime(searchQuery);
      setPrediction(data);
      
      // Also fetch next hearing prediction
      await fetchNextHearing(searchQuery);
    } catch (error: any) {
      console.error('Failed to fetch prediction:', error);
      setError(error.message || 'Failed to fetch prediction. Please check the CNR number.');
    } finally {
      setLoading({ ...loading, prediction: false });
    }
  };

  const fetchNextHearing = async (cnrNumber: string) => {
  setLoading({ ...loading, nextHearing: true });
  try {
    // Use the API method instead of direct fetch
    const data = await predictionsAPI.predictNextHearing(cnrNumber);
    setNextHearing(data);
  } catch (error) {
    console.error('Failed to fetch next hearing:', error);
    // Don't set error - this is secondary data
  } finally {
    setLoading({ ...loading, nextHearing: false });
  }
  };

  


  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-600 bg-green-50';
    if (confidence >= 0.6) return 'text-amber-600 bg-amber-50';
    return 'text-red-600 bg-red-50';
  };

  const getRiskColor = (risk: string) => {
    switch (risk.toLowerCase()) {
      case 'critical': return 'text-red-700 bg-red-100 border border-red-200';
      case 'high': return 'text-orange-600 bg-orange-50';
      case 'medium': return 'text-amber-600 bg-amber-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getStageColor = (stage: string) => {
    switch (stage) {
      case 'Evidence': return 'text-purple-600 bg-purple-50';
      case 'Arguments': return 'text-blue-600 bg-blue-50';
      case 'Admission': return 'text-green-600 bg-green-50';
      case 'Orders/Judgement': return 'text-indigo-600 bg-indigo-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center space-x-3 mb-2">
          <BrainCircuit className="h-8 w-8 text-purple-600" />
          <h1 className="text-3xl font-bold text-[#0f172a]">AI-Powered Case Predictions</h1>
        </div>
        <p className="text-gray-600">
          Advanced forecasting using historical data, judge efficiency, and case patterns
        </p>
      </div>

      {/* Search Section */}
      <div className="mb-8 p-6 bg-white rounded-2xl border border-gray-200 shadow-sm">
        <div className="flex items-center space-x-2 mb-4">
          <Search className="h-5 w-5 text-gray-500" />
          <h2 className="text-lg font-semibold">Predict Disposal Time</h2>
        </div>
        <div className="flex space-x-4">
          <div className="flex-1">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Enter CNR number (e.g., KAHC123456789)..."
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              onKeyPress={(e) => e.key === 'Enter' && fetchPrediction()}
            />
          </div>
          <Button
            variant="primary"
            onClick={fetchPrediction}
            loading={loading.prediction}
            disabled={!searchQuery.trim()}
            className="whitespace-nowrap"
          >
            Analyze Case
          </Button>
        </div>
        {error && (
          <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-sm text-red-600">{error}</p>
          </div>
        )}
      </div>

      {/* Prediction Results */}
      {prediction && (
        <div className="space-y-6 mb-8">
          {/* Main Prediction Card */}
          <div className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
            <div className="p-6 border-b border-gray-200 bg-gradient-to-r from-blue-50 to-indigo-50">
              <div className="flex items-center justify-between">
                <div>
                  <div className="flex items-center space-x-3 mb-2">
                    <div className={`px-3 py-1 rounded-full ${getStageColor(prediction.current_stage)}`}>
                      <span className="text-sm font-medium">{prediction.current_stage}</span>
                    </div>
                    <div className={`px-3 py-1 rounded-full ${getConfidenceColor(prediction.confidence)}`}>
                      <span className="text-sm font-medium">
                        {(prediction.confidence * 100).toFixed(0)}% Confidence
                      </span>
                    </div>
                  </div>
                  <h3 className="text-lg font-semibold">Disposal Time Prediction</h3>
                  <p className="text-sm text-gray-600">CNR: {prediction.cnr_number}</p>
                </div>
                <div className="text-right">
                  <div className="text-4xl font-bold text-blue-600">
                    {prediction.predicted_disposal_days}
                  </div>
                  <div className="text-sm text-gray-600">Predicted Days to Disposal</div>
                </div>
              </div>
            </div>
            
            <div className="p-6">
              {/* Prediction Factors */}
              <div className="mb-6">
                <h4 className="font-medium text-gray-700 mb-3">Prediction Factors Applied</h4>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                  {Object.entries(prediction.factors_applied).map(([key, value]) => (
                    <div key={key} className="p-3 bg-gray-50 rounded-lg">
                      <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                        {key.replace(/_/g, ' ')}
                      </div>
                      <div className="text-lg font-semibold">
                        {typeof value === 'number' ? value.toFixed(2) : value}
                        {key.includes('factor') && 'x'}
                        {key.includes('days') && ' days'}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Recommendation */}
              <div className="p-4 bg-amber-50 border border-amber-200 rounded-lg">
                <div className="flex items-center space-x-2 mb-2">
                  <Target className="h-5 w-5 text-amber-600" />
                  <h4 className="font-medium text-amber-800">Recommendation</h4>
                </div>
                <p className="text-amber-900">{prediction.recommendation}</p>
              </div>
            </div>
          </div>

          {/* Next Hearing Prediction */}
          {nextHearing && (
            <div className="bg-white rounded-2xl border border-gray-200 shadow-sm p-6">
              <div className="flex items-center space-x-2 mb-4">
                <Calendar className="h-5 w-5 text-green-600" />
                <h3 className="text-lg font-semibold">Next Hearing Prediction</h3>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="p-4 bg-green-50 rounded-lg">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-green-700">Predicted Date</p>
                      <p className="text-2xl font-bold text-green-800">
                        {nextHearing.predicted_next_hearing
                            ? new Date(nextHearing.predicted_next_hearing).toLocaleDateString()
                            : 'N/A'}
                      </p>
                    </div>
                    <Clock className="h-8 w-8 text-green-600" />
                  </div>
                  <p className="text-sm text-green-600 mt-2">
                    Based on {nextHearing.basis}
                  </p>
                </div>
                <div className="p-4 bg-blue-50 rounded-lg">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-blue-700">Days Until Next Hearing</p>
                      <p className="text-2xl font-bold text-blue-800">
                        {nextHearing.predicted_gap_days} days
                      </p>
                    </div>
                    <TrendingDown className="h-8 w-8 text-blue-600" />
                  </div>
                  <p className="text-sm text-blue-600 mt-2">
                    Last hearing: {nextHearing.last_hearing_date ? new Date(nextHearing.last_hearing_date).toLocaleDateString() : 'N/A'}
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      )}


    </div>
  );
}