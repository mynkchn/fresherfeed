import { useEffect, useMemo, useState } from "react";

const API_BASE = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");

function BriefcaseIcon() {
  return (
    <svg viewBox="0 0 32 32" aria-hidden="true">
      <path d="M3 19.2 14.2 8a2.55 2.55 0 0 1 3.6 0l9.1 9.1a2.55 2.55 0 0 1 0 3.6l-7.1 7.1v-8.3l-3.8-3.8-7.5 7.5v5.1H3v-9.1Z" />
    </svg>
  );
}

function SearchIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="11" cy="11" r="6" />
      <path d="m16 16 4 4" />
    </svg>
  );
}

function ExternalIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M14 5h5v5M19 5l-9 9M8 7H5v12h12v-3" />
    </svg>
  );
}

export default function App() {
  const [jobs, setJobs] = useState([]);
  const [city, setCity] = useState("");
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError("");

    const params = new URLSearchParams({ fresher_only: "true" });
    if (city) params.set("city", city);
    if (query.trim()) params.set("q", query.trim());

    fetch(`${API_BASE}/jobs?${params}`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`Request failed with status ${response.status}`);
        return response.json();
      })
      .then(setJobs)
      .catch((requestError) => {
        if (requestError.name !== "AbortError") {
          setError("Could not load jobs. Check that the API is running.");
        }
      })
      .finally(() => setLoading(false));

    return () => controller.abort();
  }, [city, query]);

  const cities = useMemo(
    () => [
      "Bengaluru",
      "Gurugram",
      "Mumbai",
      "Navi Mumbai",
      "New Delhi",
      "Pune",
    ],
    [],
  );

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="wordmark" href="/" aria-label="Fresher Feed home">
          <span className="wordmark-mark"><BriefcaseIcon /></span>
          <span className="wordmark-name">fresher<span>feed</span></span>
        </a>
        <a className="nav-action" href="#jobs">
          Browse jobs <span aria-hidden="true">↘</span>
        </a>
      </header>

      <main>
        <section className="hero">
          <div className="hero-gradient" />
          <div className="hero-copy">
            <p className="eyebrow">JOBS / FRESHERS</p>
            <h1>Find your next<br />first job.</h1>
            <p className="hero-description">
              Curated entry-level roles, internships, and fresher positions.
            </p>
          </div>
        </section>

        <section className="feed-section" id="jobs" aria-labelledby="feed-title">
          <div className="feed-header">
            <div>
              <p className="eyebrow">LATEST OPENINGS</p>
              <h2 id="feed-title">Fresher roles</h2>
            </div>
            <span className="result-count">{loading ? "Loading" : `${jobs.length} jobs`}</span>
          </div>

          <div className="filters">
            <label className="search-field">
              <span className="sr-only">Search roles</span>
              <SearchIcon />
              <input
                type="search"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Search role or company"
              />
            </label>
            <label className="city-field">
              <span className="sr-only">Filter by city</span>
              <select value={city} onChange={(event) => setCity(event.target.value)}>
                <option value="">All cities</option>
                {cities.map((cityName) => (
                  <option key={cityName} value={cityName}>{cityName}</option>
                ))}
              </select>
            </label>
          </div>

          {error && <div className="message error" role="alert">{error}</div>}
          {!loading && !error && jobs.length === 0 && (
            <div className="message">No matching roles found.</div>
          )}

          <div className="job-grid" aria-live="polite">
            {jobs.map((job) => (
              <article className="job-card" key={job.id || `${job.company}-${job.title}-${job.url}`}>
                <div className="job-card-top">
                  <span className="job-id">{job.id}</span>
                  <span className="job-date">{job.posted_on}</span>
                </div>
                <div>
                  <h3>{job.title}</h3>
                  <p className="company">{job.company}</p>
                </div>
                <div className="job-meta">
                  <span>{job.city}</span>
                  <span>{job.experience}</span>
                </div>
                <a className="job-link" href={job.url} target="_blank" rel="noreferrer">
                  View role <ExternalIcon />
                </a>
              </article>
            ))}
          </div>
        </section>
      </main>

      <footer>
        <span>Fresher Feed</span>
        <span>Entry-level opportunities</span>
      </footer>
    </div>
  );
}
