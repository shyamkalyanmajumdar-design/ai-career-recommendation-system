
import { useState, useEffect } from 'react';

import Login from './Login';
import Register from './Register';
import Assessment from './Assessment';
import Recommendations from './Recommendations';

function App() {
  const [showLogin, setShowLogin] = useState(true);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [currentPage, setCurrentPage] = useState('dashboard');

  // Controls whether an assessment is new or a retake
  const [assessmentMode, setAssessmentMode] = useState('start');

  useEffect(() => {
    const token = localStorage.getItem('token');

    if (token) {
      setIsLoggedIn(true);
    }
  }, []);

  // Start a normal assessment
  const handleStartAssessment = () => {
    setAssessmentMode('start');
    setCurrentPage('assessment');
  };

  // Start a completely fresh assessment
  const handleRetakeAssessment = () => {
    setAssessmentMode('retake');
    setCurrentPage('assessment');
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsLoggedIn(false);
    setCurrentPage('dashboard');
    setAssessmentMode('start');
  };

  const handleLogin = () => {
    setIsLoggedIn(true);
    setCurrentPage('dashboard');
  };

  const handleAssessmentComplete = () => {
    setCurrentPage('recommendations');
    setAssessmentMode('start');
  };

  if (!isLoggedIn) {
    return (
      <div style={{
        maxWidth: '450px',
        margin: '70px auto',
        padding: '30px',
        background: 'white',
        borderRadius: '16px',
        boxShadow: '0 10px 25px rgba(0,0,0,0.08)'
      }}>
        <h1 style={{
          color: '#4f46e5',
          textAlign: 'center',
          letterSpacing: '1px'
        }}>
          EDUCATION ADVISOR
        </h1>

        {showLogin ? (
          <Login
            onSwitchToRegister={() => setShowLogin(false)}
            onLoginSuccess={handleLogin}
          />
        ) : (
          <Register
            onSwitchToLogin={() => setShowLogin(true)}
          />
        )}
      </div>
    );
  }

  return (
    <div className="app-layout">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <h1 className="brand">
          EDUCATION ADVISOR
        </h1>

        <p className="sidebar-label">
          MAIN MENU
        </p>

        <nav className="sidebar-nav">

          <button
            className={`nav-button ${
              currentPage === 'dashboard' ? 'active' : ''
            }`}
            onClick={() => setCurrentPage('dashboard')}
          >
            <span>⌂</span>
            Dashboard
          </button>

          <button
            className={`nav-button ${
              currentPage === 'assessment' ? 'active' : ''
            }`}
            onClick={handleStartAssessment}
          >
            <span>▤</span>
            Assessment
          </button>

          <button
            className={`nav-button ${
              currentPage === 'recommendations' ? 'active' : ''
            }`}
            onClick={() => setCurrentPage('recommendations')}
          >
            <span>✧</span>
            Recommendations
          </button>

        </nav>

        <div className="sidebar-bottom">
          <button
            className="logout-button"
            onClick={handleLogout}
          >
            Log Out
          </button>
        </div>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main-area">

        <header className="topbar">
          <div>
            <h2 className="topbar-title">
              {currentPage === 'dashboard' && 'Dashboard'}
              {currentPage === 'assessment' && 'Career Assessment'}
              {currentPage === 'recommendations' && 'Career Recommendations'}
            </h2>

            <p className="topbar-subtitle">
              AI-powered career guidance platform
            </p>
          </div>
        </header>

        {/* DASHBOARD PAGE */}
        {currentPage === 'dashboard' && (
          <div>

            <section className="welcome-card">
              <h2>Welcome to Education Advisor!</h2>

              <p>
                Discover your strengths, explore career opportunities
                and receive AI-powered career recommendations based
                on your assessment responses.
              </p>

              <button onClick={handleStartAssessment}>
                Start Career Assessment →
              </button>
            </section>

            <div className="dashboard-grid">

              <div className="dashboard-card">
                <div className="dashboard-icon">▤</div>

                <h3>Career Assessment</h3>

                <p>
                  Answer 36 carefully designed questions to help
                  identify your interests and strengths across
                  six career domains.
                </p>

                <button onClick={handleStartAssessment}>
                  Take Assessment
                </button>
              </div>

              <div className="dashboard-card">
                <div className="dashboard-icon">✧</div>

                <h3>AI Career Recommendations</h3>

                <p>
                  Explore career domains predicted by our trained
                  Machine Learning model and discover matching
                  career paths.
                </p>

                <button
                  onClick={() => setCurrentPage('recommendations')}
                >
                  View Recommendations
                </button>
              </div>

            </div>

            <div className="dashboard-card">
              <h3>About Education Advisor</h3>

              <p>
                Education Advisor is an AI/ML-based career guidance
                system that uses a Logistic Regression prediction
                model to identify a student's preferred career domain
                from assessment responses.
              </p>
            </div>

          </div>
        )}

        {/* ASSESSMENT PAGE */}
        {currentPage === 'assessment' && (
          <Assessment
            key={assessmentMode}
            mode={assessmentMode}
            onComplete={handleAssessmentComplete}
          />
        )}

        {/* RECOMMENDATIONS PAGE */}
        {currentPage === 'recommendations' && (
          <Recommendations
            onRetake={handleRetakeAssessment}
          />
        )}

      </main>
    </div>
  );
}

export default App;
