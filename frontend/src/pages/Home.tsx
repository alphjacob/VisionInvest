
import { Link } from 'react-router-dom';
import './Home.css';

function Home() {
  return (
    <div className="home-container">

      {/* Navigation */}
      <nav className="navbar">
        <h2>VISIONINVEST</h2>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#about">About</a>
          <a href="#features">Features</a>
          <Link to="/login" className="nav-login">
            Login
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="hero-section" id="home">

        <div className="hero-content">
          <span className="hero-tag">
            AI-POWERED INVESTIGATION PLATFORM
          </span>

          <h1>
            Smarter CCTV Analysis.
            <br />
            <span>Faster Investigations.</span>
          </h1>

          <p>
            Transform CCTV footage into meaningful insights
            using Artificial Intelligence. Detect events,
            analyze video and support investigations with
            intelligent video analysis.
          </p>

          <div className="hero-buttons">
            <Link to="/login" className="get-started-btn">
              Get Started →
            </Link>

            <a href="#about" className="learn-more-btn">
              Learn More
            </a>
          </div>
        </div>

      </section>

      {/* About Section */}
      <section className="about-section" id="about">
        <h2>About VISIONINVEST</h2>

        <p>
          VISIONINVEST is an AI-assisted CCTV investigation
          decision support system designed to help investigators
          analyze surveillance footage, identify important events
          and organize investigation-related information.
        </p>
      </section>

      {/* Features Section */}
      <section className="features-section" id="features">

        <h2>Our Key Features</h2>

        <p className="features-subtitle">
          Intelligent tools to support modern investigations.
        </p>

        <div className="features-container">

          <div className="feature-card">
            <div className="feature-icon">◉</div>
            <h3>Object Detection</h3>
            <p>
              Identify people, vehicles and other important
              objects from CCTV footage using AI.
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">⌕</div>
            <h3>Intelligent Video Search</h3>
            <p>
              Find relevant video segments using investigation
              details and visual information.
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">▤</div>
            <h3>Investigation Timeline</h3>
            <p>
              Organize detected events and important evidence
              in a structured investigation timeline.
            </p>
          </div>

        </div>
      </section>

      {/* Footer */}
      <footer className="home-footer">
        <h3>VISIONINVEST</h3>
        <p>
          AI-Powered CCTV Investigation Decision Support System
        </p>
        <p className="copyright">
          © 2026 VISIONINVEST. All rights reserved.
        </p>
      </footer>

    </div>
  );
}

export default Home;
