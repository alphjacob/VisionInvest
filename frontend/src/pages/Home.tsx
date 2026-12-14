import { Link } from 'react-router-dom';
import './Home.css';

function Home() {
  return (
    <div className="home-container">

      <nav className="navbar">
        <h2>VISIONINVEST</h2>

        <div className="nav-links">
          <a href="#">Home</a>
          <a href="#">About</a>
          <a href="#">Features</a>
          <Link to="/login">Login</Link>
        </div>
      </nav>

      <section className="hero-section">
        <h1>AI-Powered CCTV Investigation</h1>

        <p>
          Intelligent video analysis and investigation
          support using Artificial Intelligence.
        </p>

        <Link to="/login" className="get-started-btn">
  Get Started
</Link>
      </section>

    </div>
  );
}

export default Home;