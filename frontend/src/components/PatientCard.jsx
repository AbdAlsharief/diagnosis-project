import PropTypes from 'prop-types';
import './PatientCard.css';

const PatientCard = ({ patient, onSelect }) => {
  return (
    <div 
      className="patient-card" 
      onClick={() => onSelect(patient.id)}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onSelect(patient.id);
        }
      }}
    >
      <div className="patient-card-header">
        <h3 className="patient-name">{patient.name}</h3>
        <span className="blood-type-badge">{patient.blood_type}</span>
      </div>
      <div className="patient-details">
        <span className="patient-info">{patient.age} years old</span>
        <span className="patient-info-separator">•</span>
        <span className="patient-info">{patient.gender}</span>
      </div>
    </div>
  );
};

PatientCard.propTypes = {
  patient: PropTypes.shape({
    id: PropTypes.number.isRequired,
    name: PropTypes.string.isRequired,
    age: PropTypes.number,
    gender: PropTypes.string,
    blood_type: PropTypes.string,
  }).isRequired,
  onSelect: PropTypes.func.isRequired,
};

export default PatientCard;
