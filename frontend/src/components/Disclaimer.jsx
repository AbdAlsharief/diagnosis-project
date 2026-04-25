import './Disclaimer.css';

const Disclaimer = () => {
  return (
    <div className="disclaimer">
      <div className="disclaimer-header">
        <span className="disclaimer-icon">ℹ️</span>
        <h4>Medical Disclaimer</h4>
      </div>
      <p className="disclaimer-text">
        This AI-powered assessment is for informational purposes only and is not a substitute for professional medical advice, diagnosis, or treatment. 
        Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition. 
        Never disregard professional medical advice or delay in seeking it because of something you have read in this assessment.
      </p>
    </div>
  );
};

export default Disclaimer;
