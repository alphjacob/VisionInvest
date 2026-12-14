
import { useState } from 'react';
import './Login.css';
import { Link } from 'react-router-dom';

function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');

  function handleLogin() {
    if (email === '' || password === '') {
      setMessage('Please enter email and password');
    } else {
      setMessage('Login form submitted successfully!');
    }
  }

  return (
    <div className="login-container">
      <div className="login-card">

        <h1>VISIONINVEST</h1>
        <p className="subtitle">
          AI-Powered CCTV Investigation System
        </p>

        <h2>Welcome Back</h2>
        <p>Please login to continue</p>

        <input
          type="email"
          placeholder="Enter your email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <input
          type="password"
          placeholder="Enter your password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button onClick={handleLogin}>Login</button>
        
        <p>
         Back to <Link to="/">Home</Link>
        </p>
        <p>{message}</p>

      </div>
    </div>
  );
}

export default Login;
