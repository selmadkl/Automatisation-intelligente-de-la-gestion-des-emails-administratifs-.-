import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { ThemeProvider } from "./context/ThemeContext";
import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import EmailsPage from "./pages/EmailsPage";
import ExpediteurPage from "./pages/ExpediteurPage";
import PrivateRoute from "./components/PrivateRoute";
import { setAuthToken } from "./services/api"; // adapte le chemin selon où est App.jsx

const savedToken = localStorage.getItem("token");
if (savedToken) setAuthToken(savedToken);

function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Navigate to="/login" />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/dashboard" element={
            <PrivateRoute><DashboardPage /></PrivateRoute>
          } />
          <Route path="/emails" element={
            <PrivateRoute><EmailsPage /></PrivateRoute>
          } />
          <Route path="/expediteurs" element={
            <PrivateRoute><ExpediteurPage /></PrivateRoute>
          } />
        </Routes>
      </BrowserRouter>
    </ThemeProvider>
  );
}

export default App;