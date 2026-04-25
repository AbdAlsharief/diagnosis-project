import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getHistory } from '../services/api';
import DiagnosisCard from '../components/DiagnosisCard';
import './History.css';

const History = () => {
  const [visits, setVisits] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        setLoading(true);
        setError(null);

        // Get patient ID from localStorage
        const patientId = localStorage.getItem('patientId');
        if (!patientId) {
          setError('Patient not authenticated. Please log in again.');
          navigate('/');
          return;
        }

        const response = await getHistory(parseInt(patientId));
        // Sort visits by date descending (most recent first)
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
      <div className="history-container">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading your visit history...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="history-container">
        <div className="error-state">
          <h2>Error</h2>
          <p className="error-message">{error}</p>
          <button onClick={() => window.location.reload()} className="retry-button">
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="history-container">
      <div className="history-header">
        <h1>Visit History</h1>
        <p>Your past diagnosis assessments</p>
      </div>

      {visits.length === 0 ? (
        <div className="empty-state">
          <p>No visit history yet.</p>
          <button onClick={() => navigate('/symptoms')} className="action-button">
            Get Your First Assessment
          </button>
        </div>
      ) : (
        <>
          <div className="visits-list">
            {visits.map((visit) => (
              <DiagnosisCard key={visit.id} visit={visit} />
            ))}
          </div>
          <div className="history-actions">
            <button onClick={() => navigate('/symptoms')} className="action-button">
              New Assessment
            </button>
          </div>
        </>
      )}
    </div>
  );
};

export default History;
