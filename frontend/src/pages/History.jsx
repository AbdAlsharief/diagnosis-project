import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getHistory } from '../services/api';

const History = () => {
  const [visits, setVisits] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        setLoading(true);
        setError(null);
        const patientId = localStorage.getItem('patientId');
        if (!patientId) { navigate('/'); return; }
        const response = await getHistory(parseInt(patientId));
        const sortedVisits = response.data.sort((a, b) =>
          new Date(b.created_at) - new Date(a.created_at)
        );
        setVisits(sortedVisits);
      } catch (err) {
        setError(err.message || 'Failed to load visit history');
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, [navigate]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="w-12 h-12 border-4 border-primary/20 border-t-primary rounded-full animate-spin"></div>
      </div>
    );
  }

  if (error) {
    return (
      <main className="flex-1 max-w-container-max w-full mx-auto px-4 md:px-gutter py-lg">
        <div className="bg-error-container text-on-error-container p-6 rounded-xl border border-error/20 text-center">
          <span className="material-symbols-outlined text-4xl mb-4">error</span>
          <h2 className="text-xl font-bold mb-2">Something went wrong</h2>
          <p className="mb-6">{error}</p>
          <button onClick={() => window.location.reload()} className="px-6 py-2 bg-error text-on-error rounded-lg hover:opacity-90">
            Retry
          </button>
        </div>
      </main>
    );
  }

  const filteredVisits = visits.filter((v) => {
    if (!searchTerm) return true;
    const term = searchTerm.toLowerCase();
    return (
      v.symptoms?.toLowerCase().includes(term) ||
      v.possible_conditions?.toLowerCase().includes(term) ||
      v.recommendation?.toLowerCase().includes(term) ||
      new Date(v.created_at).toLocaleDateString().includes(term)
    );
  });

  return (
    <main className="flex-1 max-w-container-max w-full mx-auto px-4 md:px-gutter py-lg">
      <div className="mb-lg">
        <h1 className="font-headline-lg text-headline-lg text-on-surface">Consultation History</h1>
      </div>

      {/* Search & Filters */}
      <section className="flex flex-col md:flex-row gap-md mb-xl items-start md:items-center">
        <div className="relative flex-1 w-full max-w-2xl">
          <span className="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-outline">search</span>
          <input
            className="w-full pl-12 pr-4 py-3 rounded-lg border border-outline-variant bg-surface-container-lowest focus:border-secondary focus:border-2 focus:outline-none font-body-md text-body-md transition-all text-on-surface placeholder:text-outline shadow-sm"
            placeholder="Search symptoms, dates, or diagnoses..."
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        <div className="flex gap-sm overflow-x-auto w-full md:w-auto pb-2 md:pb-0 no-scrollbar pt-2 md:pt-0">
          <button className="px-5 py-2 rounded-full bg-secondary text-on-secondary font-label-sm text-label-sm whitespace-nowrap shadow-sm hover:opacity-90 transition-opacity">Recent</button>
          <button className="px-5 py-2 rounded-full bg-surface-container-lowest border border-outline-variant text-on-surface-variant hover:bg-surface-container transition-colors font-label-sm text-label-sm whitespace-nowrap">Urgent</button>
          <button className="px-5 py-2 rounded-full bg-surface-container-lowest border border-outline-variant text-on-surface-variant hover:bg-surface-container transition-colors font-label-sm text-label-sm whitespace-nowrap">Follow-up</button>
        </div>
      </section>

      {/* Cards Grid */}
      {filteredVisits.length === 0 ? (
        <div className="text-center py-16">
          <span className="material-symbols-outlined text-6xl text-outline mb-4">history</span>
          <h2 className="font-headline-md text-headline-md text-on-surface mb-2">No consultation history</h2>
          <p className="font-body-md text-body-md text-on-surface-variant mb-6">Start your first AI-powered consultation to see results here.</p>
          <button
            onClick={() => navigate('/symptoms')}
            className="bg-secondary text-on-secondary font-label-sm text-label-sm px-6 py-3 rounded-DEFAULT flex items-center gap-2 hover:opacity-90 transition-opacity shadow-sm mx-auto"
          >
            <span className="material-symbols-outlined text-[18px]">add</span>
            Start New Consultation
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-md">
          {filteredVisits.map((visit, index) => {
            const hasRedFlags = visit.red_flags && visit.red_flags !== '[]' && visit.red_flags !== '';
            let conditions = [];
            try {
              conditions = typeof visit.possible_conditions === 'string' ? JSON.parse(visit.possible_conditions) : visit.possible_conditions || [];
            } catch { conditions = []; }

            return (
              <article
                key={visit.id}
                className={`bg-surface-container-lowest rounded-xl p-md shadow-[0_4px_20px_rgba(26,35,126,0.05)] flex flex-col gap-sm hover:-translate-y-1 transition-transform duration-200 relative overflow-hidden ${
                  hasRedFlags ? 'border border-error/30' : 'border border-outline-variant'
                }`}
              >
                {hasRedFlags && <div className="absolute top-0 left-0 w-1 h-full bg-error"></div>}
                <div className={`flex justify-between items-center mb-xs ${hasRedFlags ? 'pl-2' : ''}`}>
                  <span className="font-label-sm text-label-sm text-on-surface-variant">
                    {new Date(visit.created_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                  </span>
                  {hasRedFlags ? (
                    <span className="px-3 py-1 bg-error-container text-on-error-container rounded-full font-label-sm text-[11px] tracking-wide flex items-center gap-1">
                      <span className="material-symbols-outlined text-[14px]">warning</span> Action Req
                    </span>
                  ) : (
                    <span className="px-3 py-1 bg-tertiary-container text-on-tertiary-container rounded-full font-label-sm text-[11px] tracking-wide">Reviewed</span>
                  )}
                </div>
                <h2 className={`font-headline-md text-headline-md text-on-surface ${hasRedFlags ? 'pl-2' : ''}`}>
                  {conditions.length > 0 ? (typeof conditions[0] === 'string' ? conditions[0] : conditions[0]?.condition || 'General Assessment') : 'General Assessment'}
                </h2>
                <p className={`font-body-md text-body-md text-on-surface-variant line-clamp-3 mb-2 flex-1 ${hasRedFlags ? 'pl-2' : ''}`}>
                  {visit.symptoms}
                </p>
                <div className={`mt-auto pt-sm border-t border-surface-variant flex items-start gap-3 bg-surface p-3 rounded-lg ${hasRedFlags ? 'ml-2' : ''}`}>
                  <span className="material-symbols-outlined text-secondary mt-1" style={{ fontVariationSettings: "'FILL' 1" }}>medical_information</span>
                  <div>
                    <p className="font-label-sm text-label-sm text-secondary mb-1">AI Preliminary Assessment</p>
                    <p className="font-body-md text-[14px] text-on-surface leading-tight">
                      {visit.recommendation ? visit.recommendation.substring(0, 120) + (visit.recommendation.length > 120 ? '...' : '') : 'Assessment complete.'}
                    </p>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </main>
  );
};

export default History;
