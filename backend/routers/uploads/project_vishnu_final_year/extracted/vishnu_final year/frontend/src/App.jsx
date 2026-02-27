import React from "react";
import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import AnalysisResult from "./pages/AnalysisResult";
import "./index.css";

/**
 * Root application component with routing.
 */
export default function App() {
  return (
    <BrowserRouter>
      <div className="app-layout">
        {/* Header / Navigation */}
        <header className="app-header">
          <h1>
            <span className="icon">🔬</span>
            Project Authenticity Evaluator
          </h1>
          <nav>
            <NavLink to="/" end>
              Dashboard
            </NavLink>
          </nav>
        </header>

        {/* Main Content */}
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/analysis/:projectId" element={<AnalysisResult />} />
          </Routes>
        </main>

        {/* Footer */}
        <footer
          style={{
            textAlign: "center",
            padding: "var(--space-md) var(--space-xl)",
            borderTop: "1px solid var(--border-color)",
            fontSize: "var(--text-sm)",
            color: "var(--color-text-muted)",
          }}
        >
          AI-Based Project Authenticity & Engineering Depth Evaluation System
          &nbsp;•&nbsp; Built for Academic Excellence
        </footer>
      </div>
    </BrowserRouter>
  );
}
