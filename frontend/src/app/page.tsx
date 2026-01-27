'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useLanguage } from '@/contexts/LanguageContext';
import StatCard from '@/components/common/StatCard';
import Button from '@/components/common/Button';
import { api } from '@/lib/api';
import { AnalyticsSummary } from '@/lib/types';
import { 
  BarChart3, 
  BrainCircuit, 
  AlertTriangle,
  FileText,
  Scale,
  Clock,
  TrendingUp 
} from 'lucide-react';

export default function HomePage() {
  const router = useRouter();
  const { t } = useLanguage();
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSummary();
  }, []);

  const fetchSummary = async () => {
    try {
      const data = await api.analytics.getSummary();
      setSummary(data);
    } catch (error) {
      console.error('Failed to fetch summary:', error);
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    {
      title: t('total_cases'),
      value: loading ? '...' : summary?.total_cases?.toLocaleString() || '0',
      icon: FileText,
      description: 'Total cases in system',
    },
    {
      title: t('civil_cases'),
      value: loading ? '...' : summary?.total_cases?.toLocaleString() || '0',
      icon: Scale,
      description: 'All cases are civil',
    },
    {
      title: 'Criminal Cases',
      value: '0',
      icon: AlertTriangle,
      description: 'No criminal cases in dataset',
    },
    {
      title: t('pending_over_year'),
      value: loading ? '...' : summary?.pending_over_1_year?.toLocaleString() || '0',
      icon: Clock,
      description: 'Cases pending > 365 days',
    },
  ];

  return (
    <div className="min-h-screen bg-[#f8fafc]">
      {/* Hero Section */}
      <div className="pt-20 pb-16 px-8 text-center">
        <h1 className="text-5xl font-bold text-[#0f172a] mb-6">
          Nyayadrishti
        </h1>
        <p className="text-xl text-gray-600 mb-12 max-w-3xl mx-auto">
          Judicial Case Management Dashboard for faster case disposal, effective monitoring, 
          and transparent access to case insights.
        </p>
      </div>

      {/* Stats Section */}
      <div className="px-8 mb-12">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 max-w-6xl mx-auto">
          {statCards.map((card, index) => (
            <StatCard
              key={index}
              title={card.title}
              value={card.value}
              description={card.description}
              icon={card.icon}
              className="border-2 border-gray-200 shadow-sm"
            />
          ))}
        </div>
      </div>

      {/* Call to Action Section */}
      <div className="px-8">
        <div className="max-w-4xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <Button
              variant="primary"
              size="lg"
              fullWidth
              className="h-35 pb-5 flex flex-col items-center justify-center space-y-3"
              onClick={() => router.push('/analytics')}
            >
              
              <BarChart3 className="h-8 w-8"/>
              <span className="text-lg font-semibold">Analytics Dashboard</span>
              <span className="text-sm opacity-90">Visual insights across cases, timelines, judges</span>
            </Button>

            <Button
              variant="primary"
              size="lg"
              fullWidth
              className="h-35 pb-5 flex flex-col items-center justify-center space-y-3"
              onClick={() => router.push('/predictions')}
            >
              <BrainCircuit className="h-8 w-8" />
              <span className="text-lg font-semibold">AI Predictions</span>
              <span className="text-sm opacity-90">Forecast hearings, delays, disposal patterns</span>
            </Button>

            <Button
              variant="primary"
              size="lg"
              fullWidth
              className="h-35 pb-5 flex flex-col items-center justify-center space-y-3"
              onClick={() => router.push('/anomaly-detection')}
            >
              <AlertTriangle className="h-8 w-8" />
              <span className="text-lg font-semibold">Anomaly Detection</span>
              <span className="text-sm opacity-90">Identify unusual case durations & patterns</span>
            </Button>
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="mt-16 pt-8 pb-12 px-8 border-t border-gray-200">
        <div className="max-w-6xl mx-auto text-center">
          <p className="text-gray-600 mb-4">
            Law & Justice • Developed by Nyayadrishti
          </p>
        </div>
      </div>
    </div>
  );
}