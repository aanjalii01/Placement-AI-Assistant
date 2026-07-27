import { Route, Routes } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";

import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import ResumeAnalyzer from "./pages/ResumeAnalyzer.jsx";
import ResumeImprover from "./pages/ResumeImprover.jsx";
import JDMatcher from "./pages/JDMatcher.jsx";
import CoverLetter from "./pages/CoverLetter.jsx";
import Roadmap from "./pages/Roadmap.jsx";
import CodingQuestions from "./pages/CodingQuestions.jsx";
import MockInterview from "./pages/MockInterview.jsx";
import PerformanceDashboard from "./pages/PerformanceDashboard.jsx";

function Protected({ children }) {
  return (
    <ProtectedRoute>
      <Layout>{children}</Layout>
    </ProtectedRoute>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      <Route path="/" element={<Protected><Dashboard /></Protected>} />
      <Route path="/resume" element={<Protected><ResumeAnalyzer /></Protected>} />
      <Route path="/resume/improve" element={<Protected><ResumeImprover /></Protected>} />
      <Route path="/match" element={<Protected><JDMatcher /></Protected>} />
      <Route path="/cover-letter" element={<Protected><CoverLetter /></Protected>} />
      <Route path="/roadmap" element={<Protected><Roadmap /></Protected>} />
      <Route path="/coding-questions" element={<Protected><CodingQuestions /></Protected>} />
      <Route path="/interview/:type" element={<Protected><MockInterview /></Protected>} />
      <Route path="/performance" element={<Protected><PerformanceDashboard /></Protected>} />
    </Routes>
  );
}
