
import { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

export default function Recommendations({ onRetake }) {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchRecommendations = async () => {
      const token = localStorage.getItem('token');

      if (!token) {
        setError('Please log in to view your recommendations.');
        setLoading(false);
        return;
      }

      try {
        const response = await axios.get(
          `${API_URL}/recommendations/`,
          {
            headers: {
              Authorization: `Bearer ${token}`
            }
          }
        );

        setResults(response.data);

      } catch (err) {
        if (err.response?.status === 401) {
          setError('Your session has expired. Please log in again.');
        } else if (err.response?.status === 400) {
          setError('Please complete your assessment first.');
        } else if (err.response?.status === 404) {
          setError('No careers found for your predicted domain.');
        } else {
          setError(
            err.response?.data?.detail ||
            'Unable to load recommendations. Please try again.'
          );
        }
      } finally {
        setLoading(false);
      }
    };

    fetchRecommendations();
  }, []);

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '40px' }}>
        <h2>Analyzing Your Responses...</h2>
        <p>Our AI model is identifying suitable career domains.</p>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ textAlign: 'center', padding: '30px' }}>
        <h2>Unable to Load Recommendations</h2>
        <p style={{ color: 'red' }}>{error}</p>

        <button onClick={onRetake}>
          Go to Assessment
        </button>
      </div>
    );
  }

  if (!results) {
    return <p>No recommendation data available.</p>;
  }

  const careers = results.recommended_careers || [];
  const probabilities = results.probabilities || {};

  // Sort domains from highest to lowest probability
  const sortedProbabilities = Object.entries(probabilities)
    .sort((a, b) => b[1] - a[1]);

  return (
    <div className="recommendations-page">

      <h2>Your AI-Powered Career Recommendations</h2>

      {/* Predicted Domain */}
      <div
        style={{
          background: '#f8fafc',
          padding: '1.5rem',
          borderRadius: '12px',
          border: '1px solid #e2e8f0',
          marginBottom: '2rem'
        }}
      >
        <p style={{ color: '#64748b', margin: 0 }}>
          YOUR PREDICTED CAREER DOMAIN
        </p>

        <h2 style={{ color: '#4f46e5', marginBottom: '8px' }}>
          {results.predicted_domain}
        </h2>

        <p style={{ color: '#64748b', margin: 0 }}>
          Based on the patterns identified in your assessment responses
        </p>
      </div>

      {/* Domain Probabilities */}
      <section style={{ marginBottom: '2rem' }}>
        <h3>Career Domain Prediction Analysis</h3>

        <p style={{ color: '#64748b' }}>
          The following values represent the probabilities estimated
          by the trained Logistic Regression model.
        </p>

        {sortedProbabilities.map(([domain, probability]) => (
          <div key={domain} style={{ marginBottom: '16px' }}>

            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                marginBottom: '6px'
              }}
            >
              <strong>{domain}</strong>
              <strong>{Number(probability).toFixed(2)}%</strong>
            </div>

            <div
              style={{
                height: '12px',
                background: '#e2e8f0',
                borderRadius: '10px',
                overflow: 'hidden'
              }}
            >
              <div
                style={{
                  width: `${Math.max(0, Math.min(100, Number(probability)))}%`,
                  height: '100%',
                  background:
                    domain === results.predicted_domain
                      ? '#4f46e5'
                      : '#94a3b8',
                  borderRadius: '10px',
                  transition: 'width 0.5s ease'
                }}
              />
            </div>

          </div>
        ))}
      </section>

      {/* Recommended Careers */}
      <section>
        <h3>Recommended Career Paths</h3>

        <p style={{ color: '#64748b' }}>
          These careers match your predicted domain:
          {' '}
          <strong>{results.predicted_domain}</strong>
        </p>

        {careers.length > 0 ? (
          <div className="recommendations-container">

            {careers.map((career) => (
              <div key={career.id} className="career-card">

                <span className="career-category">
                  {career.category || results.predicted_domain}
                </span>

                <h3 className="career-title">
                  {career.title}
                </h3>

                <p style={{ color: '#555', lineHeight: '1.5' }}>
                  {career.description}
                </p>

                <hr />

                <p>
                  <strong>Qualifications:</strong>{' '}
                  {career.qualifications || 'Not specified'}
                </p>

                <p>
                  <strong>Required Skills:</strong>{' '}
                  {career.required_skills || 'Not specified'}
                </p>

                <p>
                  <strong>Education Level:</strong>{' '}
                  {career.education_level || 'Not specified'}
                </p>

                <p>
                  <strong>Salary Range:</strong>{' '}
                  {career.salary_range || 'Not specified'}
                </p>

                <p>
                  <strong>Career Outlook:</strong>{' '}
                  {career.outlook
                    ? career.outlook.replace(/_/g, ' ')
                    : 'Not specified'}
                </p>

                <p>
                  <strong>Possible Pathways:</strong>{' '}
                  {career.possible_pathways || 'Not specified'}
                </p>

              </div>
            ))}

          </div>
        ) : (
          <p>No careers found for this predicted domain.</p>
        )}
      </section>

      {/* Model Disclaimer */}
      <div
        style={{
          background: '#fff7ed',
          border: '1px solid #fed7aa',
          padding: '1rem',
          borderRadius: '10px',
          marginTop: '2rem'
        }}
      >
        <strong>About this prediction</strong>

        <p style={{ color: '#9a3412', marginBottom: 0 }}>
          {results.model_note ||
            'This prototype model uses synthetic training data. Its predictions are indicative and require validation with real student data.'}
        </p>
      </div>

      {/* Retake Assessment */}
      <div style={{ marginTop: '2rem', textAlign: 'center' }}>
        <button onClick={onRetake}>
          Retake Assessment
        </button>
      </div>

    </div>
  );
}
