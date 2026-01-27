import React from 'react';
import { SEVERITY_COLORS } from '@/lib/constants';

interface SeverityBadgeProps {
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info';
  children: React.ReactNode;
}

export default function SeverityBadge({ severity, children }: SeverityBadgeProps) {
  return (
    <span
      className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
      style={{
        backgroundColor: `${SEVERITY_COLORS[severity]}20`,
        color: SEVERITY_COLORS[severity],
      }}
    >
      {children}
    </span>
  );
}