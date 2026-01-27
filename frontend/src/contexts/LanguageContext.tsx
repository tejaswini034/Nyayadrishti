'use client';

import React, { createContext, useContext, useState, ReactNode } from 'react';
import { LANGUAGES } from '@/lib/constants';

interface LanguageContextType {
  language: string;
  setLanguage: (lang: string) => void;
  t: (key: string) => string;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

// Simple translation dictionary
const translations: Record<string, Record<string, string>> = {
  en: {
    // Navigation
    'home': 'Home',
    'analytics': 'Analytics',
    'predictions': 'AI Predictions',
    'anomaly': 'Anomaly Detection',
    'search': 'Search',
    'login': 'Login',
    'logout': 'Logout',
    'dashboard': 'Dashboard',
    
    // Common
    'total_cases': 'Total Cases',
    'civil_cases': 'Civil Cases',
    'criminal_cases': 'Criminal Cases',
    'pending_over_year': 'Pending > 1 Year',
    'search_by': 'Search by',
    'search_by_cnr': 'CNR Number',
    'search_by_judge': 'Judge Name',
    'search_by_lawyer': 'Lawyer Name',
    'enter_search': 'Enter search term...',
    
    // Status
    'pending': 'Pending',
    'disposed': 'Disposed',
    'urgent': 'Urgent',
    'admission': 'Admission',
    'evidence': 'Evidence',
    'arguments': 'Arguments',
    'judgment': 'Judgment',
    'court': 'Court',
    'stage': 'Stage',
    'status': 'Status',
  },
  hi: {
    'home': 'होम',
    'analytics': 'विश्लेषण',
    'predictions': 'एआई भविष्यवाणी',
    'anomaly': 'असामान्यता पहचान',
    'search': 'खोज',
    'login': 'लॉगिन',
    'logout': 'लॉगआउट',
    'dashboard': 'डैशबोर्ड',
    'total_cases': 'कुल मामले',
    'civil_cases': 'दीवानी मामले',
    'criminal_cases': 'आपराधिक मामले',
    'pending_over_year': 'एक वर्ष से लंबित',
  },
  ta: {
    'home': 'முகப்பு',
    'analytics': 'பகுப்பாய்வு',
    'predictions': 'AI கணிப்புகள்',
    'anomaly': 'அசாதாரணங்கள்',
    'search': 'தேடல்',
    'login': 'உள்நுழைவு',
    'logout': 'வெளியேறு',
    'dashboard': 'டாஷ்போர்டு',
    'total_cases': 'மொத்த வழக்குகள்',
    'civil_cases': 'சிவில் வழக்குகள்',
    'criminal_cases': 'குற்ற வழக்குகள்',
    'pending_over_year': '1 வருடம் மேல் நிலுவை',
  },
  kn: {
    'home': 'ಮುಖಪುಟ',
    'analytics': 'ವಿಶ್ಲೇಷಣೆ',
    'predictions': 'AI ಭವಿಷ್ಯವಾಣಿಗಳು',
    'anomaly': 'ಅಸಾಮಾನ್ಯತೆಗಳು',
    'search': 'ಹುಡುಕು',
    'login': 'ಲಾಗಿನ್',
    'logout': 'ಲಾಗ್‌ಔಟ್',
    'dashboard': 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್',
    'total_cases': 'ಒಟ್ಟು ಪ್ರಕರಣಗಳು',
    'civil_cases': 'ಸಿವಿಲ್ ಪ್ರಕರಣಗಳು',
    'criminal_cases': 'ಕ್ರಿಮಿನಲ್ ಪ್ರಕರಣಗಳು',
    'pending_over_year': '1 ವರ್ಷಕ್ಕಿಂತ ಹೆಚ್ಚು ಬಾಕಿ',
  },
};

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguage] = useState('en');

  const t = (key: string): string => {
    return translations[language]?.[key] || translations.en[key] || key;
  };

  const value: LanguageContextType = {
    language,
    setLanguage,
    t,
  };

  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (context === undefined) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
}