import { useState } from 'react';
import PropTypes from 'prop-types';
import './DiagnosisCard.css';

const DiagnosisCard = ({ visit }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const truncateText = (text, maxLength = 100) => {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
  };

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
    <div className="diagnosis-card">
      <div 
        className="diagnosis-card-header"
        onClick={() => setIsExpanded(!isExpanded)}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            setIsExpanded(!isExpanded);
          }
        }}
      >
        <div className="diagnosis-card-info">
          <div className="diagnosis-date">{formatDate(visit.created_at)}</div>
          <div className="diagnosis-symptoms">
            {isExpanded ? visit.symptoms : truncateText(visit.symptoms)}
          </div>
        </div>
        <span className={`urgency-badge ${getUrgencyClass(visit.urgency)}`}>
          {visit.urgency}
        </span>
        <span className="expand-icon">{isExpanded ? '▼' : '▶'}</span>
      </div>

      {isExpanded && (
        <div className="diagnosis-card-details">
          <div className="diagnosis-section">
            <h4>Possible Conditions</h4>
            {visit.possible_conditions && visit.possible_conditions.length > 0 ? (
              <ul className="conditions-list">
                {visit.possible_conditions.map((condition, index) => (
                  <li key={index} className="condition-item">
                    <div className="condition-header">
                      <span className="condition-name">{condition.condition}</span>
                      <span className={`likelihood-badge likelihood-${condition.likelihood}`}>
                        {condition.likelihood}
                      </span>
                    </div>
                    {condition.explanation && (
                      <p className="condition-explanation">{condition.explanation}</p>
                    )}
                  </li>
                ))}
              </ul>
            ) : (
              <p>No conditions identified</p>
            )}
          </div>

          {visit.red_flags && visit.red_flags.length > 0 && (
            <div className="diagnosis-section">
              <h4>Red Flags</h4>
              <ul className="red-flags-list">
                {visit.red_flags.map((flag, index) => (
                  <li key={index}>{flag}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="diagnosis-section">
            <h4>Recommendation</h4>
            <p>{visit.recommendation}</p>
          </div>
        </div>
      )}
    </div>
  );
};

DiagnosisCard.propTypes = {
  visit: PropTypes.shape({
    id: PropTypes.number.isRequired,
    symptoms: PropTypes.string.isRequired,
    urgency: PropTypes.string.isRequired,
    created_at: PropTypes.string.isRequired,
    possible_conditions: PropTypes.arrayOf(
      PropTypes.shape({
        condition: PropTypes.string.isRequired,
        likelihood: PropTypes.string.isRequired,
        explanation: PropTypes.string,
      })
    ),
    red_flags: PropTypes.arrayOf(PropTypes.string),
    recommendation: PropTypes.string,
  }).isRequired,
};

export default DiagnosisCard;
