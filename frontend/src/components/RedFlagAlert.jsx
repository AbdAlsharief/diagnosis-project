import PropTypes from 'prop-types';
import './RedFlagAlert.css';

const RedFlagAlert = ({ redFlags }) => {
  if (!redFlags || redFlags.length === 0) {
    return null;
  }

  return (
    <div className="red-flag-alert">
      <div className="red-flag-header">
        <span className="red-flag-icon">⚠️</span>
        <h3>Critical Warning Signs Detected</h3>
      </div>
      <ul className="red-flag-list">
        {redFlags.map((flag, index) => (
          <li key={index}>{flag}</li>
        ))}
      </ul>
      <p className="red-flag-action">
        These symptoms require immediate medical attention. Please seek emergency care or contact your healthcare provider right away.
      </p>
    </div>
  );
};

RedFlagAlert.propTypes = {
  redFlags: PropTypes.arrayOf(PropTypes.string).isRequired,
};

export default RedFlagAlert;
