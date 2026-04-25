import { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import RedFlagAlert from '../components/RedFlagAlert';
import Disclaimer from '../components/Disclaimer';
import './Result.css';

const Result = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [showRawAssessment, setShowRawAssessment] = useState(false);

  const diagnosis = location.state?.diagnosis;

  if (!diagnosis) {
    return (
      <div className="result-container">
        <div className="error-state">
          <h2>No Diagnosis Data</h2>
          <p>No diagnosis information available. Please submit your symptoms first.</p>
          <button onClick={() => navigate('/symptoms')} className="action-button">
            Go to Symptoms
          </button>
        </div>
      </div>
    );
  }

  const getUrgencyClass = (urgency) => {
    switch (urgency?.toLowerCase()) {
      case 'immediate':
        return 'urgency-immediate';
      case 'within 24h':
        return 'urgency-24h';
      case 'schedule appointment':
        return 'urgency-schedule';
      case 'monitor at home':
        return 'urgency-monitor';
      default:
        return 'urgency-default';
    }
  };

  return (
    <div className="result-container">
      <div className="result-header">
        <h1>Your Diagnosis Assessment</h1>
        <p>Based on your symptoms and medical history</p>
      </div>

      {/* Urgency Level */}
      <div className="urgency-section">
        <h3>Urgency Level</h3>
        <div className={`urgency-display ${getUrgencyClass(diagnosis.urgency)}`}>
          {diagnosis.urgency}
        </div>
      </div>

      {/* Red Flags */}
      {diagnosis.red_flags && diagnosis.red_flags.length > 0 && (
        <RedFlagAlert redFlags={diagnosis.red_flags} />
      )}

      {/* Possible Conditions */}
      <div className="result-section">
        <h2>Possible Conditions</h2>
        {diagnosis.possible_conditions && diagnosis.possible_conditions.length > 0 ? (
          <div className="conditions-grid">
            {diagnosis.possible_conditions.map((condition, index) => (
              <div key={index} className="condition-card">
                <div className="condition-card-header">
                  <h3>{condition.condition}</h3>
                  <span className={`likelihood-badge likelihood-${condition.likelihood}`}>
                    {condition.likelihood} likelihood
                  </span>
                </div>
                {condition.explanation && (
                  <p className="condition-explanation">{condition.explanation}</p>
                )}
              </div>
            ))}
          </div>
        ) : (
          <p>No specific conditions identified.</p>
        )}
      </div>

      {/* Recommendations */}
      <div className="result-section">
        <h2>Recommendations</h2>
        <div className="recommendation-box">
          <p>{diagnosis.recommendation}</p>
        </div>
      </div>

      {/* Raw Assessment */}
      {diagnosis.raw_assessment && (
        <div className="result-section">
          <button
            onClick={() => setShowRawAssessment(!showRawAssessment)}
            className="toggle-button"
          >
            {showRawAssessment ? '▼' : '▶'} View Full Raw Assessment
          </button>
          {showRawAssessment && (
            <div className="raw-assessment">
              <pre>{diagnosis.raw_assessment}</pre>
            </div>
          )}
        </div>
      )}

      {/* Disclaimer */}
      <Disclaimer />

      {/* Actions */}
      <div className="result-actions">
        <button onClick={() => navigate('/history')} className="action-button">
          View History
        </button>
        <button onClick={() => navigate('/symptoms')} className="action-button secondary">
          New Assessment
        </button>
      </div>
    </div>
  );
};

export default Result;
