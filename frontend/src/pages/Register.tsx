
import { Link } from 'react-router-dom';
import './Register.css';

function Register() {
  return (
    <div className="register-container">
      <div className="register-card">

        <div className="register-logo">
          <h1>VISIONINVEST</h1>
          <p>AI-Powered CCTV Investigation System</p>
        </div>

        <h2>Create Account</h2>
        <p className="register-description">
          Join VISIONINVEST to get started
        </p>

        <input
          type="text"
          placeholder="Enter your full name"
        />

        <input
          type="email"
          placeholder="Enter your email"
        />

        <input
          type="password"
          placeholder="Create password"
        />

        <button>Register</button>

        <p className="register-footer">
          Already have an account? <Link to="/login">Login</Link>
        </p>

        <p className="home-link">
          <Link to="/">← Back to Home</Link>
        </p>

      </div>
    </div>
  );
}

export default Register;
