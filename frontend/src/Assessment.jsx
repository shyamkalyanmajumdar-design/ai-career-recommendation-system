
import { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

export default function Assessment({ onComplete, mode = 'start' }) {
  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [attemptId, setAttemptId] = useState(null);

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  // ------------------------------------------
  // 1. FETCH QUESTIONS AND START ATTEMPT
  // ------------------------------------------

  useEffect(() => {
    const initializeAssessment = async () => {
      const token = localStorage.getItem('token');

      if (!token) {
        setError('Please log in to start your assessment.');
        setLoading(false);
        return;
      }

      const headers = {
        Authorization: `Bearer ${token}`
      };

      try {
        // Fetch assessment questions
        const response = await axios.get(
          `${API_URL}/assessments/questions`
        );

        const fetchedQuestions = response.data;

        // Expected question codes Q01-Q36
        const expectedCodes = Array.from(
          { length: 36 },
          (_, index) => `Q${String(index + 1).padStart(2, '0')}`
        );

        const actualCodes = fetchedQuestions.map(
          (question) => question.question_code
        );

        // Validate questionnaire
        if (
          fetchedQuestions.length !== 36 ||
          !expectedCodes.every(
            (code, index) => actualCodes[index] === code
          )
        ) {
          throw new Error(
            'Invalid questionnaire. Expected questions Q01 to Q36.'
          );
        }

        setQuestions(fetchedQuestions);

        // Select the correct backend endpoint
        const endpoint =
          mode === 'retake'
            ? '/assessments/retake'
            : '/assessments/start';

        // Start or retake assessment
        const attemptResponse = await axios.post(
          `${API_URL}${endpoint}`,
          {},
          { headers }
        );

        // Store the attempt ID
        setAttemptId(attemptResponse.data.id);

      } catch (err) {
        if (err.response?.status === 401) {
          setError('Session expired. Please log in again.');
        } else {
          setError(
            err.response?.data?.detail ||
            err.message ||
            'Unable to initialize assessment.'
          );
        }
      } finally {
        setLoading(false);
      }
    };

    initializeAssessment();

  }, [mode]);

  // ------------------------------------------
  // 2. SUBMIT ANSWER
  // ------------------------------------------

  const handleAnswer = async (score) => {
    if (submitting) return;

    const token = localStorage.getItem('token');
    const currentQuestion = questions[currentIndex];

    if (!token) {
      setError('Your session has expired. Please log in again.');
      return;
    }

    if (!attemptId) {
      setError('Assessment attempt not found. Please restart.');
      return;
    }

    if (!currentQuestion) {
      setError('Question not found. Please refresh the page.');
      return;
    }

    setSubmitting(true);
    setError('');

    const headers = {
      Authorization: `Bearer ${token}`
    };

    try {
      // Save answer with its attempt ID
      await axios.post(
        `${API_URL}/assessments/responses`,
        {
          attempt_id: attemptId,
          question_id: currentQuestion.id,
          score: score
        },
        { headers }
      );

      // Move to the next question
      if (currentIndex + 1 < questions.length) {
        setCurrentIndex((prevIndex) => prevIndex + 1);
      } else {

        // --------------------------------------
        // 3. COMPLETE THE ASSESSMENT
        // --------------------------------------

        await axios.post(
          `${API_URL}/assessments/complete`,
          null,
          {
            params: {
              attempt_id: attemptId
            },
            headers
          }
        );

        // Navigate only after successful completion
        onComplete();
      }

    } catch (err) {
      if (err.response?.status === 401) {
        setError('Session expired. Please log in again.');
      } else {
        setError(
          err.response?.data?.detail ||
          'Failed to submit your answer. Please try again.'
        );
      }
    } finally {
      setSubmitting(false);
    }
  };

  // ------------------------------------------
  // 4. LOADING STATE
  // ------------------------------------------

  if (loading) {
    return <p>Preparing your assessment...</p>;
  }

  // ------------------------------------------
  // 5. ERROR STATE
  // ------------------------------------------

  if (error && questions.length === 0) {
    return (
      <p style={{ color: 'red' }}>
        {error}
      </p>
    );
  }

  if (questions.length === 0) {
    return <p>No assessment questions found.</p>;
  }

  if (!attemptId) {
    return (
      <p style={{ color: 'red' }}>
        {error || 'Unable to start assessment. Please try again.'}
      </p>
    );
  }

  // ------------------------------------------
  // 6. PROGRESS CALCULATION
  // ------------------------------------------

  const currentQuestion = questions[currentIndex];

  const progressPercentage =
    ((currentIndex + 1) / questions.length) * 100;

  // ------------------------------------------
  // 7. ASSESSMENT UI
  // ------------------------------------------

  return (
    <div>
      <h2>
        {mode === 'retake'
          ? 'Retake Career Assessment'
          : 'Career Assessment'}
      </h2>

      <div
        style={{
          background: '#e2e8f0',
          height: '8px',
          borderRadius: '4px',
          margin: '1rem 0'
        }}
      >
        <div
          style={{
            background: '#4f46e5',
            height: '100%',
            borderRadius: '4px',
            width: `${progressPercentage}%`,
            transition: 'width 0.3s ease'
          }}
        />
      </div>

      <p style={{ color: '#64748b', fontSize: '0.875rem' }}>
        Question {currentIndex + 1} of {questions.length}
      </p>

      <p style={{ color: '#64748b', fontSize: '0.8rem' }}>
        {currentQuestion.question_code}
      </p>

      <div className="question-card">

        <h3 className="question-text">
          {currentQuestion.question_text}
        </h3>

        {error && (
          <p style={{ color: 'red' }}>
            {error}
          </p>
        )}

        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            gap: '10px',
            marginTop: '2rem'
          }}
        >
          {[1, 2, 3, 4, 5].map((score) => (
            <button
              key={score}
              onClick={() => handleAnswer(score)}
              disabled={submitting}
              className="option-button"
              style={{
                width: 'auto',
                flex: 1,
                padding: '1rem 0',
                opacity: submitting ? 0.5 : 1,
                cursor: submitting ? 'not-allowed' : 'pointer'
              }}
            >
              {submitting ? '...' : score}
            </button>
          ))}
        </div>

        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            marginTop: '10px',
            fontSize: '12px',
            color: '#64748b',
            fontWeight: 'bold'
          }}
        >
          <span>Strongly Disagree</span>
          <span>Strongly Agree</span>
        </div>

      </div>
    </div>
  );
}
