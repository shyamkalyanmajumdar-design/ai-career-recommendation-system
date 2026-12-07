
import { useState } from 'react';
import axios from 'axios';

export default function Register({ onSwitchToLogin }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();

    setMessage('');
    setLoading(true);

    try {
      await axios.post('http://localhost:8000/auth/register', {
        email: email.trim().toLowerCase(),
        password: password
      });

      setMessage('Account created successfully! Redirecting to login...');

      setTimeout(() => {
        onSwitchToLogin();
      }, 2000);

    } catch (err) {
      if (err.response) {
        setMessage(
          err.response.data.detail || 'Registration failed.'
        );
      } else {
        setMessage(
          'Unable to connect to the server. Check whether the backend is running.'
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        maxWidth: '400px',
        margin: '50px auto',
        fontFamily: 'sans-serif'
      }}
    >
      <h2>Sign Up</h2>

      {message && (
        <p
          style={{
            color: message.includes('successfully') ? 'green' : 'red'
          }}
        >
          {message}
        </p>
      )}

      <form
        onSubmit={handleSubmit}
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: '15px'
        }}
      >
        <input
          type="email"
          placeholder="New Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          style={{ padding: '10px' }}
        />

        <input
          type="password"
          placeholder="New Password (minimum 8 characters)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          minLength={8}
          maxLength={72}
          required
          style={{ padding: '10px' }}
        />

        <button
          type="submit"
          disabled={loading}
          style={{
            padding: '10px',
            background: 'green',
            color: 'white',
            border: 'none',
            cursor: loading ? 'not-allowed' : 'pointer'
          }}
        >
          {loading ? 'Creating Account...' : 'Sign Up'}
        </button>
      </form>

      <p style={{ marginTop: '15px', textAlign: 'center' }}>
        Already have an account?{' '}

        <button
          onClick={onSwitchToLogin}
          style={{
            background: 'none',
            border: 'none',
            color: 'blue',
            textDecoration: 'underline',
            cursor: 'pointer'
          }}
        >
          Log In
        </button>
      </p>
    </div>
  );
}
