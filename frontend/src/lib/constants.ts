export const APP_NAME = 'Nyayadrishti';
export const APP_DESCRIPTION = 'Judicial Case Management Dashboard';

export const STAGE_COLORS: Record<string, string> = {
  'Admission': '#3B82F6',
  'Evidence': '#10B981',
  'Arguments': '#F59E0B',
  'Orders/Judgement': '#EF4444',
  'Final Disposal': '#8B5CF6',
  'Default': '#6B7280',
};

export const SEVERITY_COLORS: Record<string, string> = {
  'critical': '#DC2626',
  'high': '#EA580C',
  'medium': '#D97706',
  'low': '#059669',
  'info': '#3B82F6',
};

export const LANGUAGES = [
  { code: 'en', name: 'English' },
  { code: 'hi', name: 'हिन्दी (Hindi)' },
  { code: 'ta', name: 'தமிழ் (Tamil)' },
  { code: 'kn', name: 'ಕನ್ನಡ (Kannada)' },
];

export const NAVIGATION = {
  public: [
    { name: 'Analytics', href: '/analytics' },
    { name: 'AI Predictions', href: '/predictions' },
    { name: 'Anomaly Detection', href: '/anomaly-detection' },
  ],
  authenticated: [
    { name: 'Your Dashboard', href: '/dashboard' },
    { name: 'Analytics', href: '/analytics' },
    { name: 'AI Predictions', href: '/predictions' },
    { name: 'Anomaly Detection', href: '/anomaly-detection' },
  ],
};