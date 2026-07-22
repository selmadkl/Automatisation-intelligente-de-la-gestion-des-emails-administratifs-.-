import { Navigate } from "react-router-dom";
import { isAuthenticated } from "../services/api"; // ajuste le chemin si besoin

export default function PrivateRoute({ children }) {
  return isAuthenticated() ? children : <Navigate to="/login" replace />;
}