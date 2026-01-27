'use client';

import { useState, useEffect } from 'react';
import { useSearchParams, useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { api } from '@/lib/api';
import Button from '@/components/common/Button';
import SeverityBadge from '@/components/common/SeverityBadge';
import { 
  Search, 
  FileText, 
  Scale, 
  User, 
  Download,
  Calendar,
  Clock,
  AlertTriangle
} from 'lucide-react';

interface SearchResult {
  type: 'case' | 'judge' | 'lawyer' | 'judge_disambiguation' | 'lawyer_disambiguation';
  case?: any;
  hearings?: any[];
  judge_profile?: any;
  performance?: any;
  lawyer_profile?: any;
  options?: any[];
}

export default function SearchPage() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const { token } = useAuth();
  
  const [searchType, setSearchType] = useState<'cnr' | 'judge' | 'lawyer'>('cnr');
  const [searchQuery, setSearchQuery] = useState('');
  const [result, setResult] = useState<SearchResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Initialize from URL params
  useEffect(() => {
    const type = searchParams.get('type') as 'cnr' | 'judge' | 'lawyer';
    const query = searchParams.get('q');
    
    if (type && ['cnr', 'judge', 'lawyer'].includes(type)) {
      setSearchType(type);
    }
    if (query) {
      setSearchQuery(query);
      handleSearch(query, type || searchType);
    }
  }, [searchParams]);

  const handleSearch = async (query: string, type: 'cnr' | 'judge' | 'lawyer' = searchType) => {
    if (!query.trim()) return;

    setLoading(true);
    setError('');
    setResult(null);

    try {
      let searchResult: SearchResult;
      
      switch (type) {
        case 'cnr':
          searchResult = await api.search.byCNR(query, token || undefined);
          break;
        case 'judge':
          searchResult = await api.search.byJudge(query, token || undefined);
          break;
        case 'lawyer':
          searchResult = await api.search.byLawyer(query, token || undefined);
          break;
        default:
          throw new Error('Invalid search type');
      }

      setResult(searchResult);
    } catch (err: any) {
      setError(err.message || 'Search failed');
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    
    // Update URL
    router.push(`/search?type=${searchType}&q=${searchQuery}`);
    handleSearch(searchQuery);
  };

  const handleOptionSelect = async (option: any) => {
    if (searchType === 'judge' && option.judge_id) {
      const result = await api.search.byJudge(option.name, token || undefined);
      setResult(result);
    } else if (searchType === 'lawyer' && option.lawyer_id) {
      const result = await api.search.byLawyer(option.name, token || undefined);
      setResult(result);
    }
  };

  const exportPDF = async () => {
    if (!result || !token) return;

    try {
      let response: Response;
      
      if (result.type === 'case' && result.case?.cnr_number) {
        response = await api.export.exportCasePDF(result.case.cnr_number, token);
      } else if (result.type === 'judge' && result.judge_profile) {
        // Need judge_id from options or result
        const judgeId = result.options?.[0]?.judge_id || 1;
        response = await api.export.exportJudgePDF(judgeId, token);
      } else if (result.type === 'lawyer' && result.lawyer_profile) {
        const lawyerId = result.options?.[0]?.lawyer_id || 1;
        response = await api.export.exportLawyerPDF(lawyerId, token);
      } else {
        throw new Error('Cannot export this type of result');
      }

      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `search_result_${Date.now()}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
      }
    } catch (err) {
      console.error('Export failed:', err);
    }
  };

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center space-x-3 mb-2">
          <Search className="h-8 w-8 text-blue-600" />
          <h1 className="text-3xl font-bold text-[#0f172a]">Search</h1>
        </div>
        <p className="text-gray-600">Search by CNR, Judge, or Lawyer</p>
      </div>

      {/* Search Form */}
      <div className="mb-8 p-6 bg-white rounded-2xl border border-gray-200 shadow-sm">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="flex space-x-4">
            <div className="flex-1">
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Search className="h-5 w-5 text-gray-400" />
                </div>
                <select
                  value={searchType}
                  onChange={(e) => setSearchType(e.target.value as any)}
                  className="absolute left-10 top-1/2 transform -translate-y-1/2 bg-transparent border-none text-sm focus:outline-none focus:ring-0"
                >
                  <option value="cnr">CNR</option>
                  <option value="judge">Judge</option>
                  <option value="lawyer">Lawyer</option>
                </select>
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Enter search term..."
                  className="w-full pl-32 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>
            <Button
              type="submit"
              variant="primary"
              loading={loading}
              disabled={!searchQuery.trim()}
              className="whitespace-nowrap"
            >
              Search
            </Button>
          </div>
        </form>
      </div>

      {error && (
        <div className="mb-8 p-6 bg-red-50 border border-red-200 rounded-2xl">
          <div className="flex items-center space-x-3">
            <AlertTriangle className="h-6 w-6 text-red-600" />
            <div>
              <p className="font-medium text-red-800">Search Error</p>
              <p className="text-red-700">{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Results */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#0f172a]"></div>
        </div>
      ) : result && (
        <div className="space-y-8">
          {/* Export Button */}
          

          {/* Disambiguation */}
          {(result.type === 'judge_disambiguation' || result.type === 'lawyer_disambiguation') && (
            <div className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
              <div className="p-6 border-b border-gray-200">
                <h3 className="text-lg font-semibold">Multiple Matches Found</h3>
                <p className="text-gray-600">Please select the correct {searchType}:</p>
              </div>
              <div className="p-6">
                <div className="space-y-3">
                  {result.options?.map((option, index) => (
                    <button
                      key={index}
                      onClick={() => handleOptionSelect(option)}
                      className="w-full p-4 text-left border border-gray-200 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition"
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="font-medium">{option.name}</p>
                          <p className="text-sm text-gray-600">
                            {searchType === 'judge' ? option.court : option.firm}
                          </p>
                        </div>
                        <div className="text-blue-600">
                          Select →
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Case Result */}
          {result.type === 'case' && result.case && (
            <div className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
              <div className="p-6 border-b border-gray-200">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="flex items-center space-x-3 mb-2">
                      <FileText className="h-6 w-6 text-blue-600" />
                      <h3 className="text-xl font-semibold">Case Details</h3>
                    </div>
                    <div className="flex items-center space-x-4">
                      <p className="font-medium">{result.case.cnr_number}</p>
                      <SeverityBadge severity={result.case.current_status === 'Pending' ? 'medium' : 'low'}>
                        {result.case.current_status}
                      </SeverityBadge>
                      {result.case.urgency_score > 80 && (
                        <SeverityBadge severity="critical">
                          Urgent
                        </SeverityBadge>
                      )}
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="p-6">
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                  {/* Basic Info */}
                  <div>
                    <h4 className="font-semibold mb-4">Case Information</h4>
                    <div className="space-y-3">
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Case Number:</span>
                        <span className="font-medium">{result.case.case_number}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Case Type:</span>
                        <span className="font-medium">{result.case.case_type}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Court:</span>
                        <span className="font-medium">{result.case.court_name}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Current Stage:</span>
                        <span className="font-medium">{result.case.current_stage || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Assigned Judge:</span>
                        <span className="font-medium">{result.case.assigned_judge_name || 'N/A'}</span>
                      </div>
                    </div>
                  </div>

                  {/* Dates & Metrics */}
                  <div>
                    <h4 className="font-semibold mb-4">Timeline & Metrics</h4>
                    <div className="space-y-3">
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Date Filed:</span>
                        <span className="font-medium">{result.case.date_filed || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Decision Date:</span>
                        <span className="font-medium">{result.case.decision_date || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Next Hearing:</span>
                        <span className="font-medium">{result.case.next_hearing_date || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Days Pending:</span>
                        <span className="font-medium">{result.case.days_pending || '0'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Disposal Days:</span>
                        <span className="font-medium">{result.case.disposal_days || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Urgency Score:</span>
                        <span className="font-medium">{result.case.urgency_score || 'N/A'}</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Hearings */}
                {result.hearings && result.hearings.length > 0 && (
                  <div className="mt-8">
                    <h4 className="font-semibold mb-4">Hearing History</h4>
                    <div className="space-y-3">
                      {result.hearings.slice(0, 5).map((hearing: any, index: number) => (
                        <div key={index} className="p-4 border border-gray-200 rounded-lg">
                          <div className="flex justify-between mb-2">
                            <div className="flex items-center space-x-2">
                              <Calendar className="h-4 w-4 text-gray-500" />
                              <span className="font-medium">{hearing.date}</span>
                            </div>
                            <span className="text-sm text-gray-600">{hearing.stage}</span>
                          </div>
                          <p className="text-gray-700 mb-2">{hearing.purpose}</p>
                          <div className="flex items-center justify-between text-sm">
                            <div className="flex items-center space-x-4">
                              <div className="flex items-center space-x-1">
                                <User className="h-3 w-3" />
                                <span>Judges: {hearing.judges.filter(Boolean).join(', ')}</span>
                              </div>
                            </div>
                            <span className="text-gray-600">Court Hall: {hearing.court_hall}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Judge Result */}
          {result.type === 'judge' && result.judge_profile && (
            <div className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
              <div className="p-6 border-b border-gray-200">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <Scale className="h-6 w-6 text-blue-600" />
                    <div>
                      <h3 className="text-xl font-semibold">{result.judge_profile.name}</h3>
                      <p className="text-gray-600">{result.judge_profile.court}</p>
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="p-6">
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                  {/* Profile Info */}
                  <div>
                    <h4 className="font-semibold mb-4">Profile Information</h4>
                    <div className="space-y-3">
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Name:</span>
                        <span className="font-medium">{result.judge_profile.name}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Court:</span>
                        <span className="font-medium">{result.judge_profile.court || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Court Hall:</span>
                        <span className="font-medium">{result.judge_profile.court_hall || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Specialization:</span>
                        <span className="font-medium">{result.judge_profile.specialization || 'N/A'}</span>
                      </div>
                    </div>
                  </div>

                  {/* Performance */}
                  <div>
                    <h4 className="font-semibold mb-4">Performance Metrics</h4>
                    {result.performance && typeof result.performance === 'object' ? (
                      <div className="space-y-3">
                        <div className="flex justify-between border-b pb-2">
                          <span className="text-gray-600">Efficiency Score:</span>
                          <span className="font-medium">{result.performance.efficiency_score || 'N/A'}</span>
                        </div>
                        <div className="flex justify-between border-b pb-2">
                          <span className="text-gray-600">Cases Disposed:</span>
                          <span className="font-medium">{result.performance.cases_disposed || '0'}</span>
                        </div>
                        <div className="flex justify-between border-b pb-2">
                          <span className="text-gray-600">Pending Cases:</span>
                          <span className="font-medium">{result.performance.pending_cases || '0'}</span>
                        </div>
                        <div className="flex justify-between border-b pb-2">
                          <span className="text-gray-600">Clearance Rate:</span>
                          <span className="font-medium">{result.performance.clearance_rate || '0'}%</span>
                        </div>
                        <div className="flex justify-between border-b pb-2">
                          <span className="text-gray-600">Avg Disposal Days:</span>
                          <span className="font-medium">{result.performance.avg_disposal_days || '0'}</span>
                        </div>
                      </div>
                    ) : (
                      <div className="text-center py-8">
                        <p className="text-gray-600">Performance data not available</p>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Lawyer Result */}
          {result.type === 'lawyer' && result.lawyer_profile && (
            <div className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
              <div className="p-6 border-b border-gray-200">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <User className="h-6 w-6 text-blue-600" />
                    <div>
                      <h3 className="text-xl font-semibold">{result.lawyer_profile.name}</h3>
                      <p className="text-gray-600">{result.lawyer_profile.firm_name}</p>
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="p-6">
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                  {/* Profile Info */}
                  <div>
                    <h4 className="font-semibold mb-4">Profile Information</h4>
                    <div className="space-y-3">
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Name:</span>
                        <span className="font-medium">{result.lawyer_profile.name}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Firm:</span>
                        <span className="font-medium">{result.lawyer_profile.firm_name || 'Independent'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Practice Areas:</span>
                        <span className="font-medium">{result.lawyer_profile.practice_areas || 'Civil'}</span>
                      </div>
                      <div className="flex justify-between border-b pb-2">
                        <span className="text-gray-600">Years Experience:</span>
                        <span className="font-medium">{result.performance.years_experience || 'N/A'}</span>
                      </div>
                    </div>
                  </div>

                  {/* Performance */}
                  <div>
                    <h4 className="font-semibold mb-4">Performance Metrics</h4>
                    {result.performance && typeof result.performance === 'object'  ? (
                      <div className="space-y-3">
                        <div className="flex justify-between border-b pb-2">
                          <span className="text-gray-600">Active Cases:</span>
                          <span className="font-medium">{result.performance.active_cases || '0'}</span>
                        </div>
                        <div className="flex justify-between border-b pb-2">
                          <span className="text-gray-600">Success Rate:</span>
                          <span className="font-medium">{result.performance.success_rate || '0'}%</span>
                        </div>
                      </div>
                    ) : (
                      <div className="text-center py-8">
                        <p className="text-gray-600">Performance data not available</p>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}