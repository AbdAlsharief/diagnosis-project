import { Navigate } from 'react-router-dom';

const ProtectedRoute = ({ children }) => {
  const patientId = localStorage.getItem('patientId');
  
  if (!patientId) {
    return <Navigate to="/" replace />;
  }
  
  return children;
};

export default ProtectedRoute;
