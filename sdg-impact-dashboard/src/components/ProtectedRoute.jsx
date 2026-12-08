import { Navigate, useLocation } from 'react-router-dom';
import useSignedIn from './useSignedIn';

export default function ProtectedRoute({ children }) {
    const signedIn = useSignedIn();
    const location = useLocation();

    if (!signedIn) {
        // Redirect to login page but save the attempted location
        return <Navigate to="/login" state={{ from: location }} replace />;
    }

    return children;
}
