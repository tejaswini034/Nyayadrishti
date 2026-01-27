import { User, Token, Case, Hearing, AnalyticsSummary, JudgeDashboard, LawyerDashboard, Anomaly, Prediction, SearchResult} from './types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const API_V1 = `${API_BASE_URL}/api/v1`;

// Helper function for API calls
async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit & { token?: string | null}
): Promise<T> {
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
  };

  if (options?.token) {
    headers['Authorization'] = `Bearer ${options.token}`;
  }

  const response = await fetch(`${API_V1}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'API error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

// Auth endpoints
export const authAPI = {
  login: async (username: string, password: string): Promise<Token> => {
    console.log('DEBUG: Attempting login with username:', username);
    
    const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    const API_V1 = `${API_BASE_URL}/api/v1`;
    
    try {
      // Create the form data
      const formData = new URLSearchParams();
      formData.append('username', username);
      formData.append('password', password);
      // OAuth2PasswordRequestForm expects these additional fields
      formData.append('grant_type', 'password');
      formData.append('scope', '');
      formData.append('client_id', '');
      formData.append('client_secret', '');
      
      console.log('DEBUG: Form data being sent:', Object.fromEntries(formData.entries()));
      
      const response = await fetch(`${API_V1}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'Accept': 'application/json',
        },
        body: formData.toString(),
      });

      console.log('DEBUG: Response status:', response.status);
      
      const responseText = await response.text();
      console.log('DEBUG: Raw response:', responseText);
      
      if (!response.ok) {
        let errorMessage = `Login failed: ${response.status}`;
        try {
          const errorData = JSON.parse(responseText);
          console.error('DEBUG: Error data:', errorData);
          
          if (errorData.detail) {
            if (Array.isArray(errorData.detail)) {
              errorMessage = errorData.detail.map((d: any) => d.msg).join(', ');
            } else {
              errorMessage = errorData.detail;
            }
          }
        } catch {
          errorMessage = responseText || errorMessage;
        }
        throw new Error(errorMessage);
      }
      
      const tokenData = JSON.parse(responseText);
      console.log('DEBUG: Login successful, token received');
      return tokenData;
    } catch (error: any) {
      console.error('DEBUG: Login API error:', error);
      throw error;
    }
  },

  getMe: (token: string) =>
    fetchAPI<User>('/auth/me', { method: 'GET', token }),

  changePassword: (currentPassword: string, newPassword: string, token: string) =>
    fetchAPI('/auth/change-password', {
      method: 'POST',
      token,
      body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
    }),

  logout: (token: string) =>
    fetchAPI('/auth/logout', { method: 'POST', token }),
};


// Cases endpoints
export const casesAPI = {
  list: (params: {
    status?: string;
    stage?: string;
    court?: string;
    filing_year?: number;
    limit?: number;
    offset?: number;
  }, token: string) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined) query.append(key, value.toString());
    });
    return fetchAPI<{ total: number; cases: Case[] }>(`/cases?${query}`, { token });
  },

  getByCNR: (cnrNumber: string, token: string) =>
    fetchAPI<{ case: Case; hearings_count: number }>(`/cases/${cnrNumber}`, { token }),

  longPending: (days: number = 365, limit: number = 50, token: string) =>
    fetchAPI(`/cases/alerts/long-pending?days=${days}&limit=${limit}`, { token }),

  upcomingHearings: (daysAhead: number = 30, limit: number = 100, token: string) =>
    fetchAPI(`/cases/upcoming/hearings?days_ahead=${daysAhead}&limit=${limit}`, { token }),
};

// Analytics endpoints
export const analyticsAPI = {
  getSummary: () =>
    fetchAPI<AnalyticsSummary>('/analytics/summary'),

  getCaseFunnel: (year?: number, court?: string) => {
    const query = new URLSearchParams();
    if (year) query.append('year', year.toString());
    if (court) query.append('court', court);
    return fetchAPI(`/analytics/case-funnel?${query}`);
  },

  getStageDuration: (year?: number, court?: string) => {
    const query = new URLSearchParams();
    if (year) query.append('year', year.toString());
    if (court) query.append('court', court);
    return fetchAPI(`/analytics/stage-duration-analysis?${query}`);
  },

  getCourtPerformance: (year?: number) => {
    const query = new URLSearchParams();
    if (year) query.append('year', year.toString());
    return fetchAPI(`/analytics/court-performance?${query}`);
  },

  getFilingVsDisposal: (court?: string, caseType?: string) => {
    const query = new URLSearchParams();
    if (court) query.append('court', court);
    if (caseType) query.append('case_type', caseType);
    return fetchAPI(`/analytics/filing-vs-disposal?${query}`);
  },

  getStageTransitionSankey: (year?: number, court?: string, limit: number = 2000) => {
    const query = new URLSearchParams();
    if (year) query.append('year', year.toString());
    if (court) query.append('court', court);
    query.append('limit_cases', limit.toString());
    return fetchAPI(`/analytics/stage-transition-sankey?${query}`);
  },
};

// Anomalies endpoints
// In api.ts - anomaliesAPI section
export const anomaliesAPI = {
  detect: async (
    pendingDaysThreshold: number = 365,
    inactivityDays: number = 120,
    limit: number = 100,
    token?: string | null
  ) => {
    const query = new URLSearchParams({
      pending_days_threshold: pendingDaysThreshold.toString(),
      inactivity_days: inactivityDays.toString(),
      limit: limit.toString(),
    });
    
    const response = await fetch(`${API_V1}/anomalies/detect?${query}`, {
      headers: token ? { 'Authorization': `Bearer ${token}` } : {}
    });
    
    if (!response.ok) throw new Error('Failed to fetch anomalies');
    return response.json();
  },
};

// Predictions endpoints
//import { BottleneckRiskResponse } from './types';
import { NextHearingPrediction } from './types';

export const predictionsAPI = {
  

  predictDisposalTime: async (cnr: string) => {
    const res = await fetch(`${API_V1}/predictions/disposal-time/${cnr}`);
    if (!res.ok) throw new Error('Prediction failed');
    return res.json();
  },

  predictNextHearing: async (
    cnrNumber: string
  ): Promise<NextHearingPrediction> => {
    const res = await fetch(
      `${API_V1}/predictions/next-hearing/${cnrNumber}`
    );
    if (!res.ok) throw new Error('Failed to fetch next hearing prediction');
    return res.json();
  }
};

// Search endpoints
export const searchAPI = {
  byCNR: (cnrNumber: string, token?: string | null) =>
    fetchAPI<SearchResult>(`/search/cnr/${cnrNumber}`, { token }),

  byJudge: (name: string, token?: string | null) => {
    const query = new URLSearchParams({ name });
    return fetchAPI<SearchResult>(`/search/judge?${query}`, { token });
  },

  byLawyer: (name: string, token?: string | null) => {
    const query = new URLSearchParams({ name });
    return fetchAPI<SearchResult>(`/search/lawyer?${query}`, { token });
  },
};

// Judges endpoints
export const judgesAPI = {
  getDashboard: (token: string) =>
    fetchAPI<JudgeDashboard>('/judges/dashboard', { token }),

  getPerformance: (judgeName: string, token: string) =>
    fetchAPI(`/judges/performance/${judgeName}`, { token }),

  scheduleHearing: (
    cnrNumber: string,
    hearingDate: string,
    purpose: string,
    durationMinutes: number,
    token: string
  ) =>
    fetchAPI('/judges/schedule-hearing', {
      method: 'POST',
      token,
      body: JSON.stringify({
        cnr_number: cnrNumber,
        hearing_date: hearingDate,
        purpose,
        duration_minutes: durationMinutes,
      }),
    }),
};

// Lawyers endpoints
export const lawyersAPI = {
  getDashboard: (token: string) =>
    fetchAPI<LawyerDashboard>('/lawyers/dashboard', { token }),

  getNotes: (token: string, cnrNumber?: string) => {
    const query = cnrNumber ? `?cnr_number=${cnrNumber}` : '';
    return fetchAPI(`/lawyers/notes${query}`, { token });
  },

  createNote: (cnrNumber: string, notes: string, token: string) =>
    fetchAPI('/lawyers/notes', {
      method: 'POST',
      token,
      body: JSON.stringify({ cnr_number: cnrNumber, notes }),
    }),

  getReminders: (token: string, includeCompleted: boolean = false, priority?: string) => {
    const query = new URLSearchParams();
    query.append('include_completed', includeCompleted.toString());
    if (priority) query.append('priority', priority);
    return fetchAPI(`/lawyers/reminders?${query}`, { token });
  },

  createReminder: (
    cnrNumber: string,
    reminderDate: string,
    description: string,
    priority: string,
    token: string
  ) =>
    fetchAPI('/lawyers/reminders', {
      method: 'POST',
      token,
      body: JSON.stringify({
        cnr_number: cnrNumber,
        reminder_date: reminderDate,
        description,
        priority,
      }),
    }),

  getCalendar: (token: string, month?: number, year?: number) => {
    const query = new URLSearchParams();
    if (month) query.append('month', month.toString());
    if (year) query.append('year', year.toString());
    return fetchAPI(`/lawyers/calendar?${query}`, { token });
  },
};

// Translator endpoints
export const translatorAPI = {
  getLanguages: () =>
    fetchAPI('/translator/languages'),

  getInterfaceTranslations: (language: string = 'en') =>
    fetchAPI(`/translator/interface?language=${language}`),

  translateTerm: (key: string, targetLanguage: string = 'en') =>
    fetchAPI(`/translator/translate?key=${key}&target_language=${targetLanguage}`),
};

// Alerts endpoints
export const alertsAPI = {
  getLawyerAlerts: (token: string) =>
    fetchAPI('/alerts/lawyer/me', { token }),

  getJudgeAlerts: (token: string) =>
    fetchAPI('/alerts/judge/me', { token }),
};

// Export endpoints
export const exportAPI = {
  exportCasePDF: (cnrNumber: string, token: string) =>
    fetch(`${API_V1}/export/search/cnr/${cnrNumber}/pdf`, {
      headers: { Authorization: `Bearer ${token}` },
    }),

  exportJudgePDF: (judgeId: number, token: string) =>
    fetch(`${API_V1}/export/search/judge/${judgeId}/pdf`, {
      headers: { Authorization: `Bearer ${token}` },
    }),

  exportLawyerPDF: (lawyerId: number, token: string) =>
    fetch(`${API_V1}/export/search/lawyer/${lawyerId}/pdf`, {
      headers: { Authorization: `Bearer ${token}` },
    }),
};

// Combined API object
export const api = {
  auth: authAPI,
  cases: casesAPI,
  analytics: analyticsAPI,
  anomalies: anomaliesAPI,
  predictions: predictionsAPI,
  search: searchAPI,
  judges: judgesAPI,
  lawyers: lawyersAPI,
  translator: translatorAPI,
  alerts: alertsAPI,
  export: exportAPI,
};