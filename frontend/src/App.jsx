import { useEffect, useMemo, useState } from "react";
import { Cloud, Droplets, Moon, RefreshCw, Sparkles, Wind } from "lucide-react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function scoreClass(score) {
  if (score >= 66) return "good";
  if (score >= 33) return "moderate";
  return "poor";
}

function formatDate(value) {
  return new Intl.DateTimeFormat("en-IN", {
    weekday: "short",
    month: "short",
    day: "numeric",
  }).format(new Date(`${value}T00:00:00`));
}

export function App() {
  const [forecast, setForecast] = useState(null);
  const [previousWeek, setPreviousWeek] = useState(null);
  const [models, setModels] = useState([]);
  const [history, setHistory] = useState(null);
  const [error, setError] = useState("");
  const [historyError, setHistoryError] = useState("");
  const [loading, setLoading] = useState(true);
  const [historyLoading, setHistoryLoading] = useState(true);

  async function loadForecast() {
    setLoading(true);
    setError("");
    setHistoryLoading(true);
    setHistoryError("");
    try {
      const response = await fetch(`${API_URL}/api/forecast`);
      if (!response.ok) {
        const detail = await response.json().catch(() => ({}));
        throw new Error(detail.detail || "The forecast service is unavailable.");
      }
      setForecast(await response.json());
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }

    const fetchJson = async (path) => {
      const response = await fetch(`${API_URL}${path}`);
      if (!response.ok) {
        const detail = await response.json().catch(() => ({}));
        throw new Error(detail.detail || "Unable to load historical weather.");
      }
      return response.json();
    };
    const [modelsResult, historyResult, previousWeekResult] = await Promise.allSettled([
      fetchJson("/api/models"),
      fetchJson("/api/historical/summary"),
      fetchJson("/api/historical/previous-week"),
    ]);
    if (modelsResult.status === "fulfilled") setModels(modelsResult.value);
    if (historyResult.status === "fulfilled") setHistory(historyResult.value);
    if (previousWeekResult.status === "fulfilled") {
      setPreviousWeek(previousWeekResult.value);
    } else {
      setHistoryError(previousWeekResult.reason.message);
    }
    setHistoryLoading(false);
  }

  useEffect(() => {
    loadForecast();
  }, []);

  const bestNight = useMemo(
    () => forecast?.nights.reduce((best, night) => (night.score > best.score ? night : best), forecast.nights[0]),
    [forecast],
  );
  const previousNights = previousWeek?.nights || [];
  const previousAverage = previousNights.length
    ? previousNights.reduce((sum, night) => sum + night.score, 0) / previousNights.length
    : null;
  const clearestPreviousNight = previousNights.reduce(
    (best, night) => (!best || night.score > best.score ? night : best),
    null,
  );
  const previousRainfall = previousNights.reduce((sum, night) => sum + night.precipitation_mm, 0);

  return (
    <main className="app-shell">
      <nav className="nav">
        <div className="brand"><span className="brand-mark">✦</span> NIGHTSKY</div>
        <button className="refresh" onClick={loadForecast} disabled={loading}>
          <RefreshCw size={16} className={loading ? "spin" : ""} /> Refresh
        </button>
      </nav>

      <section className="hero">
        <div>
          <p className="eyebrow"><Sparkles size={14} /> WEATHER + ASTRONOMY</p>
          <h1>Find your next<br /><em>clear night.</em></h1>
          <p className="hero-copy">
            A transparent stargazing suitability forecast for {forecast?.location || "Noida, India"},
            combining cloud cover, precipitation, and moon illumination.
          </p>
        </div>
        <div className="hero-orbit"><div className="moon">◐</div><div className="orbit-dot" /></div>
      </section>

      {error && <div className="error">{error}</div>}
      {loading && !forecast && <div className="loading">Calculating the next seven nights…</div>}

      {forecast && (
        <>
          <section className="summary-grid">
            <div className="summary-card highlight">
              <span className="label">BEST UPCOMING NIGHT</span>
              <strong>{bestNight ? formatDate(bestNight.date) : "No qualifying night"}</strong>
              {bestNight ? (
                <>
                  <div className="large-score">{Math.round(bestNight.score)}<small>/100</small></div>
                  <span className={`pill ${scoreClass(bestNight.score)}`}>{bestNight.category}</span>
                </>
              ) : <p>No qualifying astronomical nights were returned.</p>}
            </div>
            <div className="summary-card">
              <span className="label">HISTORICAL TRAINING</span>
              <strong>{history?.observations.toLocaleString() || "—"} nights</strong>
              <p>{history ? `${history.from_date} → ${history.to_date}` : "Loading model data…"}</p>
            </div>
            <div className="summary-card">
              <span className="label">LOCATION</span>
              <strong>{forecast.location}</strong>
              <p>{forecast.timezone} · nautical darkness</p>
            </div>
          </section>

          {models.length > 0 && (
            <section className="details">
              <div className="section-heading"><div><p className="eyebrow">BACKTEST RESULTS</p><h2>Model confidence, measured</h2></div></div>
              <div className="model-table">
                <div className="model-head"><span>MODEL</span><span>RMSE</span><span>MAE</span><span>sMAPE</span></div>
                {models.map((model, index) => (
                  <div className={`model-row ${index === 0 ? "winner" : ""}`} key={model.model}>
                    <strong>{index === 0 ? "★ " : ""}{model.model}</strong><span>{model.rmse}</span><span>{model.mae}</span><span>{model.smape_percent}%</span>
                  </div>
                ))}
              </div>
              <p className="model-note">Lower error is better. Metrics come from the pasted chronological holdout exports.</p>
            </section>
          )}

          <section className="forecast-section">
            <div className="section-heading">
              <div><p className="eyebrow">SEVEN-DAY OUTLOOK</p><h2>Choose your night</h2></div>
              <p className="legend"><span className="dot good-dot" /> best <span className="dot moderate-dot" /> moderate <span className="dot poor-dot" /> least suitable</p>
            </div>
            <div className="night-list">
              {forecast.nights.map((night) => (
                <article className="night-row" key={night.date}>
                  <div className="date"><strong>{formatDate(night.date)}</strong><span>{night.night_hours} dark hours</span></div>
                  <div className="score-bar"><div className={`score-fill ${scoreClass(night.score)}`} style={{ width: `${night.score}%` }} /></div>
                  <div className={`row-score ${scoreClass(night.score)}`}>{Math.round(night.score)}</div>
                  <div className="pill-wrap"><span className={`pill ${scoreClass(night.score)}`}>{night.category.replace(" relative night", "")}</span></div>
                </article>
              ))}
            </div>
          </section>

          <section className="details previous-week">
            <div className="section-heading">
              <div>
                <p className="eyebrow">RECENT CONDITIONS</p>
                <h2>Last seven nights</h2>
                <p className="history-range">
                  {previousWeek
                    ? `${formatDate(previousWeek.from_date)} – ${formatDate(previousWeek.to_date)} · ${previousWeek.location}`
                    : "Archived weather with stargazing scores recalculated for each night"}
                </p>
              </div>
            </div>
            {historyLoading && <div className="loading">Loading archived weather…</div>}
            {historyError && <div className="error">{historyError}</div>}
            {previousWeek && previousNights.length === 0 && !historyLoading && (
              <div className="loading">No qualifying astronomical nights were returned for this period.</div>
            )}
            {previousWeek && previousNights.length > 0 && (
              <>
                <div className="history-summary-grid">
                  <div className="summary-card">
                    <span className="label">AVERAGE NIGHT SCORE</span>
                    <strong>{previousAverage.toFixed(1)}<small>/100</small></strong>
                  </div>
                  <div className="summary-card">
                    <span className="label">CLEAREST NIGHT</span>
                    <strong>{formatDate(clearestPreviousNight.date)}</strong>
                    <p>{clearestPreviousNight.score.toFixed(1)} suitability score</p>
                  </div>
                  <div className="summary-card">
                    <span className="label">TOTAL RAINFALL</span>
                    <strong>{previousRainfall.toFixed(1)} mm</strong>
                    <p>Across astronomical night hours</p>
                  </div>
                </div>

                <div className="history-chart-card">
                  <div className="history-chart-heading">
                    <strong>Nightly stargazing score</strong>
                    <span>Higher is better · out of 100</span>
                  </div>
                  <svg
                    className="history-chart"
                    viewBox="0 0 700 220"
                    role="img"
                    aria-label="Stargazing score trend over the previous seven nights"
                    preserveAspectRatio="none"
                  >
                    {[25, 50, 75].map((score) => {
                      const y = 180 - score * 1.5;
                      return (
                        <g key={score}>
                          <line x1="42" y1={y} x2="680" y2={y} />
                          <text x="8" y={y + 4}>{score}</text>
                        </g>
                      );
                    })}
                    {previousNights.length > 1 && (
                      <polyline
                        className="history-line"
                        points={previousNights
                          .map((night, index) => {
                            const x = 48 + (index * 624) / (previousNights.length - 1);
                            const y = 180 - night.score * 1.5;
                            return `${x},${y}`;
                          })
                          .join(" ")}
                      />
                    )}
                    {previousNights.map((night, index) => {
                      const x = previousNights.length === 1
                        ? 360
                        : 48 + (index * 624) / (previousNights.length - 1);
                      const y = 180 - night.score * 1.5;
                      return (
                        <g key={night.date}>
                          <circle className={`history-point ${scoreClass(night.score)}`} cx={x} cy={y} r="5" />
                          <title>{`${formatDate(night.date)}: ${night.score.toFixed(1)}`}</title>
                        </g>
                      );
                    })}
                  </svg>
                  <div className="history-chart-labels">
                    {previousNights.map((night) => (
                      <span key={night.date}>{formatDate(night.date)}</span>
                    ))}
                  </div>
                </div>

                <div className="history-table">
                  <div className="history-table-head">
                    <span>NIGHT</span><span>SCORE</span><span>CLOUD</span><span>RAIN</span><span>MOON</span>
                  </div>
                  {previousNights.map((night) => (
                    <div className="history-table-row" key={night.date}>
                      <strong>{formatDate(night.date)}</strong>
                      <span className={`history-score ${scoreClass(night.score)}`}>{night.score.toFixed(1)}</span>
                      <span>{night.cloud_cover.toFixed(1)}%</span>
                      <span>{night.precipitation_mm.toFixed(2)} mm</span>
                      <span>{Math.round(night.moon_illumination * 100)}%</span>
                    </div>
                  ))}
                </div>
                <p className="model-note">Scores use archived hourly weather and the same 70/20/10 cloud, precipitation, and moon-darkness formula. This is a calculated suitability estimate, not a direct sky-quality measurement.</p>
              </>
            )}
          </section>

          {bestNight && (
            <section className="details">
              <div className="section-heading"><div><p className="eyebrow">HOW TO READ THE SCORE</p><h2>Best night’s conditions, at a glance</h2></div></div>
              <div className="detail-grid">
                {[
                  [Cloud, "Cloud cover", bestNight.cloud_cover, "%", "Lower is better"],
                  [Droplets, "Precipitation", bestNight.precipitation_mm, " mm", "Lower is better"],
                  [Moon, "Moon illumination", Math.round(bestNight.moon_illumination * 100), "%", "Darker is better"],
                  [Wind, "Visibility", bestNight.visibility_km, " km", "Higher is better"],
                ].map(([Icon, title, value, unit, hint]) => (
                  <div className="detail-card" key={title}><Icon size={18} /><span>{title}</span><strong>{value}{unit}</strong><small>{hint}</small></div>
                ))}
              </div>
            </section>
          )}
          <footer>Score formula from the Phase 2 notebook · 70% cloud · 20% precipitation · 10% moon darkness</footer>
        </>
      )}
    </main>
  );
}
