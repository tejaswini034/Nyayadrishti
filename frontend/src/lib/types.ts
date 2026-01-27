// Authentication types
export interface User {
  id: number;
  username: string;
  role: 'judge' | 'lawyer' | 'admin';
  name: string;
  is_first_login: boolean;
}

export interface Token {
  access_token: string;
  token_type: string;
  user_role: string;
  user_name: string;
  is_first_login: boolean;
}

// Case types
export interface Case {
  id: number;
  cnr_number: string;
  case_number: string;
  case_type: string;
  current_status: 'Pending' | 'Disposed';
  current_stage: string;
  date_filed: string;
  days_pending: number;
  disposal_days: number;
  urgency_score: number;
  next_hearing_date: string;
  court_name: string;
  assigned_judge_name: string;
  nature_of_disposal_outcome: string;
}

export interface Hearing {
  date: string;
  stage: string;
  purpose: string;
  judges: string[];
  petitioner_advocate: string;
  respondent_advocate: string;
  court_hall: string;
}

// Analytics types
export interface FunnelStage {
  stage: string;
  case_count: number;
  percentage: number;
}

export interface AnalyticsSummary {
  total_cases: number;
  pending_cases: number;
  disposed_cases: number;
  avg_days_pending: number;
  pending_over_1_year: number;
  bottleneck_stage: string | null;
  bottleneck_avg_days: number | null;
}

// Enhanced Prediction types
export interface Prediction {
  cnr_number: string;
  current_stage: string;
  predicted_disposal_days: number;
  confidence: number;
  factors: {
    historical_average: number;
    reopening_penalty: number;
    judge_efficiency: number;
    urgency_adjustment: number;
    court_backlog: number;
    hearing_frequency: number;
  };
  recommendations: Array<{
    type: string;
    title: string;
    description: string;
    priority: string;
  }>;
}

 export interface NextHearingPrediction {
  cnr_number: string;
  current_stage: string | null;
  last_hearing_date: string | null;
  predicted_next_hearing: string | null;
  predicted_gap_days: number | null;
  confidence: number;
  basis: string;
}


// Search types
export interface SearchResult {
  type: 'case' | 'judge' | 'lawyer' | 'judge_disambiguation' | 'lawyer_disambiguation';
  case?: any;
  hearings?: Hearing[];
  judge_profile?: any;
  performance?: any;
  lawyer_profile?: any;
  options?: Array<{
    judge_id?: number;
    lawyer_id?: number;
    name: string;
    court?: string;
    firm?: string;
  }>;
}

// Judge Dashboard types (keep existing)
export interface JudgeDashboard {
  judge_profile: {
    name: string;
    court: string | null;
    specialization: string | null;
    user_id: number;
  };
  analytics_tab: {
    metrics: {
      cases_disposed: number;
      pending_cases: number;
      clearance_rate: number;
      avg_disposal_days: number;
      efficiency_score: number;
    };
    disposal_trend: Array<{ year: number; cases_disposed: number }>;
    stage_distribution: Record<string, number>;
    summary: {
      total_cases_handled: number;
      clearance_rate: number;
      efficiency_rank: string;
    };
  };
  case_management_tab: {
    total_pending: number;
    cases: Array<{
      cnr_number: string;
      case_number: string;
      case_type: string;
      current_stage: string;
      days_pending: number;
      urgency_score: number;
      next_hearing_date: string | null;
      co_judges: string[];
      lawyers: string[];
      last_hearing_date: string | null;
      notes: string;
    }>;
    summary_by_stage: Record<string, number>;
    oldest_case: number;
  };
  alerts_tab: {
    alerts: Array<{
      type: string;
      title: string;
      description: string;
      severity: string;
      action: string;
      cases: string[];
    }>;
    procedural_suggestions: Array<{
      case: string;
      current_stage: string;
      suggested_action: string;
      deadline: string;
    }>;
    summary: {
      critical_alerts: number;
      total_alerts: number;
      todays_hearings: number;
    };
  };
}

// Lawyer Dashboard types (keep existing)
export interface LawyerDashboard {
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
}

// Anomaly types (keep existing)
export interface Anomaly {
  type: string;
  cnr_number?: string;
  severity: string;
  reason: string;
  metrics: Record<string, any>;
  recommended_action: string;
}