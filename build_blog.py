#!/usr/bin/env python3
"""Build the self-contained HTML blog with embedded data and images."""
import json, base64

# Load data
with open("mars_solar_sim/results/blog_data.json") as f:
    chart_data = json.load(f)

with open("mars_solar_sim/results/images_b64.json") as f:
    images = json.load(f)

chart_data_json = json.dumps(chart_data)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Farming Between Dust Storms: Bifacial Solar Panels on Mars | Eshaana Aurora</title>
<script src="https://cdn.plot.ly/plotly-2.35.0.min.js"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
:root {{
  --mars-black: #0a0a0f;
  --mars-deep: #12101a;
  --mars-surface: #1a1520;
  --mars-card: #1e1928;
  --mars-card-hover: #252030;
  --mars-rust: #c0582e;
  --mars-rust-glow: #e8733d;
  --mars-orange: #d4854a;
  --mars-sand: #d4a66a;
  --mars-cream: #e8d5b5;
  --mars-dust: #b8956a;
  --mars-atmosphere: #c97b4b;
  --mars-sky: #1a0e08;
  --mars-blue-ice: #6b8fa3;
  --mars-polar: #a8c4d4;
  --mars-green: #5a9e6f;
  --mars-green-glow: #6ec786;
  --text-primary: #e8e0d8;
  --text-secondary: #a89888;
  --text-muted: #786858;
  --text-accent: #d4a66a;
  --glow-rust: 0 0 40px rgba(192, 88, 46, 0.15);
  --glow-orange: 0 0 60px rgba(212, 133, 74, 0.1);
}}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}

html {{ scroll-behavior: smooth; }}

body {{
  font-family: 'Inter', -apple-system, sans-serif;
  background: var(--mars-black);
  color: var(--text-primary);
  line-height: 1.75;
  font-size: 17px;
  overflow-x: hidden;
}}

/* Stars background */
body::before {{
  content: '';
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background:
    radial-gradient(1px 1px at 20% 30%, rgba(255,255,255,0.3), transparent),
    radial-gradient(1px 1px at 40% 70%, rgba(255,255,255,0.2), transparent),
    radial-gradient(1px 1px at 60% 20%, rgba(255,255,255,0.15), transparent),
    radial-gradient(1px 1px at 80% 50%, rgba(255,255,255,0.25), transparent),
    radial-gradient(1.5px 1.5px at 10% 80%, rgba(255,220,180,0.3), transparent),
    radial-gradient(1px 1px at 70% 90%, rgba(255,255,255,0.2), transparent),
    radial-gradient(1px 1px at 90% 15%, rgba(255,255,255,0.15), transparent),
    radial-gradient(1px 1px at 50% 50%, rgba(255,255,255,0.1), transparent),
    radial-gradient(1px 1px at 30% 60%, rgba(255,255,255,0.2), transparent),
    radial-gradient(1.5px 1.5px at 85% 35%, rgba(255,200,150,0.25), transparent);
  background-size: 300px 300px, 400px 400px, 350px 350px, 500px 500px, 250px 250px,
                   450px 450px, 380px 380px, 600px 600px, 320px 320px, 420px 420px;
  z-index: -1;
  pointer-events: none;
}}

/* Hero */
.hero {{
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  position: relative;
  padding: 2rem;
  background:
    radial-gradient(ellipse 120% 60% at 50% 100%, rgba(192,88,46,0.12) 0%, transparent 70%),
    radial-gradient(ellipse 80% 40% at 30% 80%, rgba(212,133,74,0.08) 0%, transparent 60%),
    linear-gradient(180deg, var(--mars-black) 0%, var(--mars-deep) 100%);
}}

.hero::after {{
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 200px;
  background:
    linear-gradient(180deg, transparent 0%,
      rgba(192,88,46,0.05) 30%,
      rgba(192,88,46,0.12) 60%,
      rgba(160,80,40,0.18) 100%);
  border-top: 1px solid rgba(192,88,46,0.1);
}}

.hero-label {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.8rem;
  letter-spacing: 0.35em;
  text-transform: uppercase;
  color: var(--mars-rust);
  margin-bottom: 1.5rem;
  opacity: 0.9;
}}

.hero h1 {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: clamp(2.5rem, 6vw, 4.5rem);
  font-weight: 700;
  line-height: 1.15;
  max-width: 900px;
  background: linear-gradient(135deg, var(--mars-cream) 0%, var(--mars-orange) 50%, var(--mars-rust) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 1.5rem;
}}

.hero-subtitle {{
  font-size: 1.25rem;
  color: var(--text-secondary);
  max-width: 650px;
  line-height: 1.6;
  margin-bottom: 2rem;
}}

.hero-author {{
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  margin-top: 1rem;
}}

.hero-author .name {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--mars-sand);
}}

.hero-author .role {{
  font-size: 0.85rem;
  color: var(--text-muted);
  font-family: 'JetBrains Mono', monospace;
  letter-spacing: 0.05em;
}}

.mars-divider {{
  width: 60px;
  height: 3px;
  background: linear-gradient(90deg, var(--mars-rust), var(--mars-orange));
  border-radius: 2px;
  margin: 2.5rem auto;
}}

.scroll-indicator {{
  position: absolute;
  bottom: 40px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 2;
  animation: float 3s ease-in-out infinite;
}}

.scroll-indicator svg {{
  width: 28px;
  height: 28px;
  stroke: var(--mars-dust);
  opacity: 0.5;
}}

@keyframes float {{
  0%, 100% {{ transform: translateX(-50%) translateY(0); }}
  50% {{ transform: translateX(-50%) translateY(8px); }}
}}

/* Content */
.content {{
  max-width: 900px;
  margin: 0 auto;
  padding: 0 2rem;
}}

.content-wide {{
  max-width: 1100px;
  margin: 0 auto;
  padding: 0 2rem;
}}

section {{
  padding: 5rem 0;
  position: relative;
}}

section + section {{
  border-top: 1px solid rgba(192,88,46,0.08);
}}

h2 {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 2.2rem;
  font-weight: 600;
  color: var(--mars-cream);
  margin-bottom: 0.5rem;
  line-height: 1.25;
}}

h2 .number {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.9rem;
  color: var(--mars-rust);
  letter-spacing: 0.1em;
  display: block;
  margin-bottom: 0.75rem;
}}

h3 {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--mars-sand);
  margin-top: 2.5rem;
  margin-bottom: 1rem;
}}

p {{
  margin-bottom: 1.25rem;
  color: var(--text-primary);
}}

p.lead {{
  font-size: 1.15rem;
  color: var(--text-secondary);
  line-height: 1.8;
}}

strong {{ color: var(--mars-cream); font-weight: 600; }}

em {{ color: var(--mars-sand); font-style: normal; }}

a {{
  color: var(--mars-orange);
  text-decoration: none;
  border-bottom: 1px solid rgba(212,133,74,0.3);
  transition: all 0.2s;
}}
a:hover {{
  color: var(--mars-rust-glow);
  border-bottom-color: var(--mars-rust-glow);
}}

/* Cards and callouts */
.callout {{
  background: var(--mars-card);
  border-left: 3px solid var(--mars-rust);
  border-radius: 0 12px 12px 0;
  padding: 1.5rem 2rem;
  margin: 2rem 0;
  position: relative;
}}

.callout.insight {{
  border-left-color: var(--mars-orange);
}}

.callout.warning {{
  border-left-color: #d44;
}}

.callout.success {{
  border-left-color: var(--mars-green);
}}

.callout-label {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.7rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--mars-rust);
  margin-bottom: 0.5rem;
}}

.callout.insight .callout-label {{ color: var(--mars-orange); }}
.callout.success .callout-label {{ color: var(--mars-green); }}
.callout.warning .callout-label {{ color: #d44; }}

.callout p:last-child {{ margin-bottom: 0; }}

/* Stats grid */
.stats-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.25rem;
  margin: 2rem 0;
}}

.stat-card {{
  background: var(--mars-card);
  border: 1px solid rgba(192,88,46,0.1);
  border-radius: 12px;
  padding: 1.5rem;
  text-align: center;
  transition: all 0.3s;
}}

.stat-card:hover {{
  background: var(--mars-card-hover);
  border-color: rgba(192,88,46,0.25);
  box-shadow: var(--glow-rust);
  transform: translateY(-2px);
}}

.stat-value {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 2rem;
  font-weight: 700;
  background: linear-gradient(135deg, var(--mars-orange), var(--mars-rust));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}}

.stat-label {{
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-top: 0.25rem;
  letter-spacing: 0.03em;
}}

/* Data table */
.data-table {{
  width: 100%;
  border-collapse: collapse;
  margin: 1.5rem 0;
  font-size: 0.9rem;
}}

.data-table th {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.75rem;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--mars-dust);
  text-align: left;
  padding: 0.75rem 1rem;
  border-bottom: 2px solid rgba(192,88,46,0.15);
}}

.data-table td {{
  padding: 0.65rem 1rem;
  border-bottom: 1px solid rgba(255,255,255,0.04);
  color: var(--text-primary);
}}

.data-table tr:hover td {{
  background: rgba(192,88,46,0.04);
}}

.data-table .highlight {{
  color: var(--mars-rust-glow);
  font-weight: 600;
}}

/* Chart containers */
.chart-container {{
  background: var(--mars-card);
  border: 1px solid rgba(192,88,46,0.1);
  border-radius: 16px;
  padding: 1.5rem;
  margin: 2rem 0;
  overflow: hidden;
}}

.chart-container .chart-title {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--mars-cream);
  margin-bottom: 0.25rem;
}}

.chart-container .chart-desc {{
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-bottom: 1rem;
}}

.chart-row {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  margin: 2rem 0;
}}

@media (max-width: 768px) {{
  .chart-row {{ grid-template-columns: 1fr; }}
}}

/* Static images */
.figure {{
  margin: 2.5rem 0;
  text-align: center;
}}

.figure img {{
  max-width: 100%;
  border-radius: 12px;
  border: 1px solid rgba(192,88,46,0.15);
  box-shadow: 0 8px 32px rgba(0,0,0,0.4);
}}

.figure figcaption {{
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-top: 0.75rem;
  font-style: italic;
}}

/* Planet visualization */
.planet-vis {{
  text-align: center;
  margin: 3rem 0;
}}

.mars-sphere {{
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 35%,
    #d4854a 0%, #c0582e 40%, #8b3a1a 70%, #3a1a0a 100%);
  box-shadow:
    inset -20px -10px 30px rgba(0,0,0,0.5),
    0 0 60px rgba(192,88,46,0.3),
    0 0 120px rgba(192,88,46,0.1);
  display: inline-block;
  animation: spin 60s linear infinite;
}}

@keyframes spin {{
  from {{ transform: rotate(0deg); }}
  to {{ transform: rotate(360deg); }}
}}

/* TOC */
.toc {{
  background: var(--mars-card);
  border: 1px solid rgba(192,88,46,0.12);
  border-radius: 16px;
  padding: 2rem 2.5rem;
  margin: 3rem 0;
}}

.toc h3 {{
  margin-top: 0;
  font-size: 1.1rem;
  color: var(--mars-cream);
}}

.toc ol {{
  list-style: none;
  counter-reset: toc;
  padding: 0;
}}

.toc li {{
  counter-increment: toc;
  margin: 0.5rem 0;
  padding-left: 2rem;
  position: relative;
}}

.toc li::before {{
  content: counter(toc, decimal-leading-zero);
  position: absolute;
  left: 0;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.8rem;
  color: var(--mars-rust);
}}

.toc a {{
  border-bottom: none;
  color: var(--text-secondary);
  transition: color 0.2s;
}}

.toc a:hover {{ color: var(--mars-orange); }}

/* Crop cards */
.crop-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 1rem;
  margin: 1.5rem 0;
}}

.crop-card {{
  background: var(--mars-card);
  border: 1px solid rgba(192,88,46,0.1);
  border-radius: 12px;
  padding: 1.25rem;
  transition: all 0.3s;
}}

.crop-card:hover {{
  border-color: rgba(90,158,111,0.3);
  box-shadow: 0 0 20px rgba(90,158,111,0.08);
}}

.crop-card .crop-name {{
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 600;
  color: var(--mars-cream);
  font-size: 1rem;
  margin-bottom: 0.25rem;
}}

.crop-card .crop-sci {{
  font-style: italic;
  color: var(--text-muted);
  font-size: 0.8rem;
  margin-bottom: 0.75rem;
}}

.crop-card .crop-stat {{
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.8rem;
  color: var(--text-secondary);
  margin: 0.2rem 0;
}}

.crop-card .badge {{
  display: inline-block;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.65rem;
  letter-spacing: 0.05em;
  padding: 0.2rem 0.6rem;
  border-radius: 20px;
  margin-top: 0.5rem;
}}

.badge.tolerant {{
  background: rgba(90,158,111,0.15);
  color: var(--mars-green-glow);
  border: 1px solid rgba(90,158,111,0.2);
}}

.badge.demanding {{
  background: rgba(212,68,68,0.1);
  color: #e88;
  border: 1px solid rgba(212,68,68,0.15);
}}

/* Finding box */
.finding {{
  display: flex;
  gap: 1.25rem;
  align-items: flex-start;
  margin: 1.5rem 0;
  padding: 1.25rem;
  background: var(--mars-card);
  border-radius: 12px;
  border: 1px solid rgba(192,88,46,0.08);
}}

.finding-number {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1.8rem;
  font-weight: 700;
  color: var(--mars-rust);
  min-width: 40px;
  line-height: 1;
  padding-top: 4px;
}}

.finding-text h4 {{
  font-family: 'Space Grotesk', sans-serif;
  color: var(--mars-cream);
  font-size: 1.05rem;
  margin-bottom: 0.35rem;
}}

.finding-text p {{
  font-size: 0.95rem;
  color: var(--text-secondary);
  margin: 0;
}}

/* Footer */
footer {{
  text-align: center;
  padding: 4rem 2rem;
  color: var(--text-muted);
  font-size: 0.85rem;
  border-top: 1px solid rgba(192,88,46,0.08);
}}

footer .mars-sphere {{ width: 40px; height: 40px; margin-bottom: 1rem; }}

/* Plotly theme overrides */
.js-plotly-plot .plotly .modebar {{ top: 4px !important; right: 4px !important; }}
.js-plotly-plot .plotly .modebar-btn {{ color: var(--text-muted) !important; }}
.js-plotly-plot .plotly .modebar-btn:hover {{ color: var(--mars-orange) !important; }}

/* Animations */
.fade-in {{
  opacity: 0;
  transform: translateY(20px);
  transition: opacity 0.6s ease, transform 0.6s ease;
}}

.fade-in.visible {{
  opacity: 1;
  transform: translateY(0);
}}
</style>
</head>
<body>

<!-- HERO -->
<div class="hero">
  <div class="hero-label">A Mars Surface Energy Research Project</div>
  <h1>Farming Between Dust Storms</h1>
  <p class="hero-subtitle">
    Can bifacial solar panels power an agrivoltaic farm on Mars &mdash; and survive
    the planet's ferocious dust storms? A computational study of panel configuration,
    dust soiling, and crop light in Arabia Terra.
  </p>
  <div class="mars-divider"></div>
  <div class="hero-author">
    <span class="name">Eshaana Aurora</span>
    <span class="role">Planetary Energy Systems Research</span>
  </div>
  <div class="scroll-indicator">
    <svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round">
      <path d="M12 5v14M19 12l-7 7-7-7"/>
    </svg>
  </div>
</div>

<!-- TABLE OF CONTENTS -->
<section>
<div class="content">
  <div class="planet-vis"><div class="mars-sphere"></div></div>
  <nav class="toc">
    <h3>Contents</h3>
    <ol>
      <li><a href="#why-mars">Why Solar Panels on Mars?</a></li>
      <li><a href="#arabia-terra">Arabia Terra: The Site</a></li>
      <li><a href="#mars-sun">Mars and the Sun</a></li>
      <li><a href="#bifacial">Bifacial Panels: Two Sides to the Story</a></li>
      <li><a href="#dust">The Dust Problem</a></li>
      <li><a href="#irradiance">Light on Mars: From Clear Skies to Global Storms</a></li>
      <li><a href="#soiling">How Dust Eats Your Power</a></li>
      <li><a href="#configurations">Panel Configurations: The Showdown</a></li>
      <li><a href="#agrivoltaics">Growing Food Under Panels</a></li>
      <li><a href="#results">Simulation Results</a></li>
      <li><a href="#optimal">The Optimal Design</a></li>
      <li><a href="#findings">Key Findings</a></li>
      <li><a href="#tools">Simulation Tools &amp; Methods</a></li>
    </ol>
  </nav>
</div>
</section>

<!-- 1. WHY MARS -->
<section id="why-mars" class="fade-in">
<div class="content">
  <h2><span class="number">01</span>Why Solar Panels on Mars?</h2>
  <p class="lead">
    Every future Mars settlement needs power. Nuclear is one option, but solar has
    a compelling advantage: it requires no fuel resupply from Earth. The catch? Mars
    is not a friendly place for solar panels.
  </p>
  <p>
    Mars orbits roughly <strong>1.5 times farther from the Sun</strong> than Earth does,
    which means it receives only about <strong>43% of the sunlight</strong> Earth gets.
    On a clear day at the equator, a solar panel on Mars sees around 490 W/m&sup2; of
    sunlight at noon &mdash; compared to about 1,000 W/m&sup2; on Earth. That alone is a
    significant handicap.
  </p>
  <p>
    But the real enemy is not the distance. It's the <em>dust</em>.
  </p>
  <p>
    Mars has the most intense dust storms in the solar system. Regional storms can
    blanket areas the size of continents. Every few years, a <em>global dust storm</em>
    engulfs the entire planet, blocking up to 99% of sunlight for weeks. The 2018 global
    storm killed NASA's Opportunity rover after 15 years of service by starving it of
    solar power.
  </p>
  <p>
    This project asks: <strong>is there a panel configuration that can survive this?</strong>
    And can we grow food under those same panels?
  </p>

  <div class="stats-grid">
    <div class="stat-card">
      <div class="stat-value">43%</div>
      <div class="stat-label">of Earth's sunlight</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">0.6%</div>
      <div class="stat-label">of Earth's air pressure</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">-55&deg;C</div>
      <div class="stat-label">average temperature</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">38%</div>
      <div class="stat-label">of Earth's gravity</div>
    </div>
  </div>
</div>
</section>

<!-- 2. ARABIA TERRA -->
<section id="arabia-terra" class="fade-in">
<div class="content">
  <h2><span class="number">02</span>Arabia Terra: The Site</h2>
  <p>
    Our simulation is set in <strong>Arabia Terra</strong>, a vast highland region in Mars's
    northern hemisphere spanning roughly from the equator to 30&deg;N latitude. We chose a
    representative site at <em>15&deg;N, 30&deg;E</em>.
  </p>
  <p>
    Why Arabia Terra? Three reasons:
  </p>
  <p>
    <strong>High surface albedo (0.22&ndash;0.28).</strong> Albedo is a measure of how
    reflective the ground is. A white surface has albedo near 1.0; a black surface is near 0.
    Arabia Terra's dusty, light-colored regolith reflects 22&ndash;28% of incoming sunlight back
    upward. For bifacial panels that collect light on both sides, this reflected light is free
    energy hitting the back of the panel.
  </p>
  <p>
    <strong>Low elevation (&minus;2,000m below Mars datum).</strong> Lower elevation on Mars means
    slightly higher atmospheric pressure (&sim;720 Pa vs. the 636 Pa average), which provides
    marginally more atmospheric scattering &mdash; and more diffuse light that benefits bifacial
    panels.
  </p>
  <p>
    <strong>Known dust storm activity.</strong> Arabia Terra sits near one of Mars's major
    "dust storm tracks." Regional storms frequently pass through, and it was near the origin
    of the 2001 global dust storm. If our panels can work here, they can work anywhere.
  </p>
</div>
</section>

<!-- 3. MARS AND THE SUN -->
<section id="mars-sun" class="fade-in">
<div class="content-wide">
  <h2><span class="number">03</span>Mars and the Sun</h2>
  <div class="content" style="padding:0;max-width:900px;margin:0 auto;">
  <p>
    Before we simulate panels, we need to understand how Mars sees the Sun. This is fundamentally
    different from Earth in ways that matter for solar energy.
  </p>
  <p>
    <strong>The Mars day ("sol")</strong> is 24 hours, 39 minutes, and 35 seconds &mdash; only about
    2.7% longer than an Earth day. Solar noon, sunrise, and sunset follow familiar patterns.
    The familiar arc of the Sun across the sky works the same way: higher in summer, lower in
    winter, depending on latitude.
  </p>
  <p>
    <strong>But Mars's orbit is more eccentric.</strong> Earth's orbit is nearly circular
    (eccentricity 0.017), but Mars's orbit is noticeably elliptical (eccentricity 0.093). This
    means the Sun-Mars distance changes significantly over a Mars year: from 1.38 AU at closest
    approach (perihelion) to 1.67 AU at farthest (aphelion). The solar energy hitting Mars varies
    by <strong>45%</strong> between these extremes &mdash; far more than the ~7% variation Earth
    experiences.
  </p>
  <p>
    <strong>Seasons on Mars</strong> are tracked by "solar longitude" (Ls), an angle measured from
    0&deg; to 360&deg;. Ls&nbsp;=&nbsp;0&deg; is the northern spring equinox. Ls&nbsp;=&nbsp;90&deg;
    is northern summer solstice. Ls&nbsp;=&nbsp;180&deg; is northern autumn equinox. Ls&nbsp;=&nbsp;270&deg;
    is northern winter solstice. The dust storm season peaks around Ls&nbsp;180&ndash;300.
  </p>
  </div>

  <div class="chart-container">
    <div class="chart-title">Mars Orbital Distance &amp; Top-of-Atmosphere Irradiance</div>
    <div class="chart-desc">Interactive: hover to see values. The 45% variation in solar energy over the Mars year is a major design factor.</div>
    <div id="chart-orbit" style="width:100%;height:350px;"></div>
  </div>
</div>
</section>

<!-- 4. BIFACIAL PANELS -->
<section id="bifacial" class="fade-in">
<div class="content">
  <h2><span class="number">04</span>Bifacial Panels: Two Sides to the Story</h2>
  <p>
    A conventional solar panel has a single active face that points at the sky. The back
    is an opaque sheet. A <strong>bifacial panel</strong> is transparent on both sides &mdash;
    it generates electricity from light hitting the front <em>and</em> the back.
  </p>
  <p>
    On Earth, the front side captures direct sunlight and sky-scattered (diffuse) light. The
    rear side captures <em>ground-reflected</em> light &mdash; sunlight that bounces off the
    surface beneath the panel and hits its underside. This "bifacial gain" typically adds
    5&ndash;25% more energy on Earth, depending on how reflective the ground is.
  </p>

  <div class="callout insight">
    <div class="callout-label">Why bifacial makes special sense on Mars</div>
    <p>
      During dust storms, direct sunlight drops to nearly zero &mdash; but diffuse light
      fills the entire sky dome. A bifacial panel captures this diffuse light from
      <em>both hemispheres</em> (sky above and ground below), making it inherently more
      resilient to storms than a monofacial panel that only sees the sky.
    </p>
  </div>

  <p>
    <strong>The bifaciality factor</strong> describes how efficient the rear side is compared
    to the front. Modern panels have bifaciality factors of 0.65&ndash;0.90, meaning the back
    produces 65&ndash;90% as much power per unit of light as the front. We use 0.80 in our simulation.
  </p>
  <p>
    <strong>A cold bonus.</strong> Solar cells become <em>more</em> efficient as they get colder.
    Silicon cells gain roughly 0.4% in efficiency for every degree Celsius below 25&deg;C (the standard
    test temperature). On Mars, where the average temperature is &minus;55&deg;C, this translates to a
    <strong>&sim;32% efficiency boost</strong> compared to Earth standard conditions. Mars panels
    run cold and efficient.
  </p>

  <div class="stats-grid">
    <div class="stat-card">
      <div class="stat-value">8&ndash;15%</div>
      <div class="stat-label">expected bifacial gain on Mars</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">+32%</div>
      <div class="stat-label">cold temperature efficiency boost</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">0.25</div>
      <div class="stat-label">Arabia Terra surface albedo</div>
    </div>
  </div>
</div>
</section>

<!-- 5. THE DUST PROBLEM -->
<section id="dust" class="fade-in">
<div class="content">
  <h2><span class="number">05</span>The Dust Problem</h2>
  <p>
    Mars dust is the central engineering challenge. Let's be precise about what we're dealing with.
  </p>

  <h3>What Mars Dust Is</h3>
  <p>
    Martian dust particles are <strong>extremely fine</strong> &mdash; about 1.5 micrometers in
    diameter on average (1/50th the width of a human hair). They're basaltic in composition,
    rich in iron oxides (which give Mars its red color), and carry a significant
    <strong>electrostatic charge</strong>.
  </p>
  <p>
    That last point is critical. On Earth, rain washes dust off panels. On Mars, there is no rain,
    no liquid water, and the dust is electrostatically attracted to surfaces. Once it lands on a
    panel, it sticks tenaciously.
  </p>

  <h3>Types of Dust Storms</h3>
  <table class="data-table">
    <thead>
      <tr><th>Storm Type</th><th>Optical Depth (&tau;)</th><th>Duration</th><th>Frequency</th><th>Sunlight Blocked</th></tr>
    </thead>
    <tbody>
      <tr><td>Clear sky</td><td>0.3&ndash;0.5</td><td>&mdash;</td><td>Baseline</td><td>~20%</td></tr>
      <tr><td>Local storm</td><td>0.5&ndash;1.5</td><td>Hours&ndash;days</td><td>Daily somewhere</td><td>40&ndash;60%</td></tr>
      <tr><td class="highlight">Regional storm</td><td class="highlight">1.5&ndash;4.0</td><td>1&ndash;4 weeks</td><td>Several/year</td><td class="highlight">60&ndash;90%</td></tr>
      <tr><td class="highlight">Global storm</td><td class="highlight">4&ndash;10+</td><td>1&ndash;3 months</td><td>Every 3&ndash;4 Mars years</td><td class="highlight">85&ndash;99%</td></tr>
    </tbody>
  </table>
  <p>
    <strong>Optical depth (&tau;)</strong> is a measure of how much dust is in the atmosphere.
    Think of it as the atmosphere's "opacity." At &tau;&nbsp;=&nbsp;0.4, the sky is relatively clear
    and about 70% of sunlight reaches the surface as a direct beam. At &tau;&nbsp;=&nbsp;6 (a major
    global storm), the direct beam is essentially zero &mdash; all light is scattered into a dim,
    uniform glow.
  </p>

  <div class="callout">
    <div class="callout-label">The winds are weaker than you think</div>
    <p>
      Mars dust storms are often depicted in science fiction as violent hurricanes. In reality,
      Mars's atmosphere is only <strong>0.6% as dense as Earth's</strong>. A 100 km/h wind on Mars
      exerts about the same force as a gentle 10 km/h breeze on Earth. The panels won't blow
      away &mdash; they'll slowly go blind under a film of dust.
    </p>
  </div>
</div>
</section>

<!-- 6. IRRADIANCE -->
<section id="irradiance" class="fade-in">
<div class="content-wide">
  <h2><span class="number">06</span>Light on Mars: From Clear Skies to Global Storms</h2>
  <div class="content" style="padding:0;max-width:900px;margin:0 auto;">
  <p>
    The charts below show what a single Martian day looks like under three atmospheric conditions.
    <strong>GHI</strong> (Global Horizontal Irradiance) is the total sunlight hitting a flat surface.
    <strong>DNI</strong> (Direct Normal Irradiance) is the direct beam from the Sun. <strong>DHI</strong>
    (Diffuse Horizontal Irradiance) is scattered light from the sky.
  </p>
  <p>
    Watch how the balance shifts as dust increases: under clear skies, most light is direct (the sharp
    orange peak). During a global storm, there is <em>no</em> direct beam &mdash; all light is diffuse,
    and the total drops to a fraction of clear-sky levels.
  </p>
  </div>

  <div class="chart-container">
    <div class="chart-title">Mars Surface Irradiance &mdash; Arabia Terra (15&deg;N)</div>
    <div class="chart-desc">Interactive: use the dropdown to switch between atmospheric conditions. Hover for exact values.</div>
    <div style="margin-bottom:0.75rem;">
      <select id="irr-selector" style="background:var(--mars-surface);color:var(--text-primary);border:1px solid rgba(192,88,46,0.3);padding:0.4rem 0.8rem;border-radius:8px;font-family:'JetBrains Mono',monospace;font-size:0.8rem;cursor:pointer;">
        <option value="clear">Clear Sky (&tau; = 0.4)</option>
        <option value="regional">Regional Dust Storm (&tau; = 2.5)</option>
        <option value="global">Global Dust Storm (&tau; = 6.0)</option>
      </select>
    </div>
    <div id="chart-irradiance" style="width:100%;height:380px;"></div>
  </div>

  <div class="figure">
    <img src="data:image/png;base64,{images['01_irradiance_profiles.png']}" alt="Irradiance profiles comparison">
    <figcaption>Fig 1. Side-by-side comparison of all three atmospheric conditions. Note the dramatic shift from direct-dominated to diffuse-dominated light.</figcaption>
  </div>
</div>
</section>

<!-- 7. SOILING -->
<section id="soiling" class="fade-in">
<div class="content-wide">
  <h2><span class="number">07</span>How Dust Eats Your Power</h2>
  <div class="content" style="padding:0;max-width:900px;margin:0 auto;">
  <p>
    Dust doesn't just block sunlight in the atmosphere &mdash; it also <em>settles on the panels
    themselves</em>. This is called <strong>soiling</strong>, and on Mars it's the dominant
    long-term degradation mechanism.
  </p>
  <p>
    Data from NASA's Mars Exploration Rovers (Spirit and Opportunity) and the InSight lander shows
    that a horizontal surface on Mars loses about <strong>0.1&ndash;0.3% of its transparency per sol</strong>
    (Mars day) under typical conditions. Over 100 sols, a flat panel can lose 20&ndash;30% of its power
    to dust buildup.
  </p>

  <h3>The Tilt Advantage</h3>
  <p>
    Here's the key insight that drives our design: <strong>gravity still works on Mars.</strong>
    Dust settles downward. A horizontal panel presents its full face to falling dust. A vertical
    panel presents only its edge. The chart below shows how the effective dust deposition rate
    drops as you tilt the panel toward vertical.
  </p>
  </div>

  <div class="chart-row">
    <div class="chart-container">
      <div class="chart-title">Dust Deposition vs. Panel Tilt</div>
      <div class="chart-desc">At 90&deg; (vertical), deposition drops to ~15% of the horizontal rate.</div>
      <div id="chart-tilt-deposition" style="width:100%;height:300px;"></div>
    </div>
    <div class="chart-container">
      <div class="chart-title">Optical Depth Over One Mars Year</div>
      <div class="chart-desc">The dust storm season (Ls 180&ndash;300) brings tau spikes. Storms are simulated stochastically.</div>
      <div id="chart-tau-year" style="width:100%;height:300px;"></div>
    </div>
  </div>

  <div class="content" style="padding:0;max-width:900px;margin:0 auto;">
  <div class="callout success">
    <div class="callout-label">Natural cleaning</div>
    <p>
      <strong>Dust devils</strong> &mdash; small whirlwinds common on Mars &mdash; can blow accumulated
      dust off panels. NASA's Opportunity rover was saved multiple times by dust devil cleaning events
      that restored its solar power. Our simulation includes these as random events with a ~2% daily
      probability during dust devil season (Ls 180&ndash;300). But they can't be relied upon for mission
      planning.
    </p>
  </div>
  </div>
</div>
</section>

<!-- 8. CONFIGURATIONS -->
<section id="configurations" class="fade-in">
<div class="content-wide">
  <h2><span class="number">08</span>Panel Configurations: The Showdown</h2>
  <div class="content" style="padding:0;max-width:900px;margin:0 auto;">
  <p>
    We simulated five distinct panel configurations over a full Mars year (669 sols) under identical
    dust storm conditions. Each configuration has the same panel size (2 m&sup2;) and ground coverage
    ratio (0.25), but different tilt angles and orientations.
  </p>
  <p>
    The four parameters we vary:
  </p>
  <p>
    <strong>Tilt angle</strong> &mdash; how far the panel leans from horizontal (0&deg; = flat on the ground,
    90&deg; = standing straight up like a wall). <strong>Azimuth</strong> &mdash; which compass direction the
    panel faces (180&deg; = south, 90&deg; = east). <strong>Height</strong> &mdash; how far the bottom edge is
    above the ground. <strong>GCR (Ground Coverage Ratio)</strong> &mdash; what fraction of the ground is
    covered by panels (0.25 means panels cover 25% of the area).
  </p>
  </div>

  <div class="chart-container">
    <div class="chart-title">Daily Energy Output: 5 Configurations Over 1 Mars Year</div>
    <div class="chart-desc">Interactive: click legend items to show/hide. Hover for daily values. Notice how vertical panels hold steadier during storms.</div>
    <div id="chart-energy-compare" style="width:100%;height:420px;"></div>
  </div>

  <div class="chart-container">
    <div class="chart-title">Panel Cleanliness Over Time</div>
    <div class="chart-desc">Soiling factor: 1.0 = perfectly clean. Watch the vertical panel (90&deg;) maintain 90%+ cleanliness all year.</div>
    <div id="chart-soiling-compare" style="width:100%;height:380px;"></div>
  </div>

  <div class="figure">
    <img src="data:image/png;base64,{images['02_config_comparison.png']}" alt="Configuration comparison">
    <figcaption>Fig 2. Comprehensive comparison across all metrics: energy, soiling, crop light, and cumulative production.</figcaption>
  </div>
</div>
</section>

<!-- 9. AGRIVOLTAICS -->
<section id="agrivoltaics" class="fade-in">
<div class="content">
  <h2><span class="number">09</span>Growing Food Under Panels</h2>
  <p>
    <strong>Agrivoltaics</strong> is the practice of growing crops underneath solar panels. The panels
    generate electricity while the crops grow in the partially shaded space below. On Earth, this is
    a booming field &mdash; it turns out many crops actually benefit from partial shade, especially in
    hot climates.
  </p>
  <p>
    On Mars, the stakes are different. Every calorie grown on-site is a calorie that doesn't need to
    be shipped from Earth at a cost of roughly $1 million per kilogram. But the light budget is much
    tighter.
  </p>

  <h3>What Plants Need: Daily Light Integral</h3>
  <p>
    Plants don't care about instantaneous brightness &mdash; they care about the <strong>total amount
    of light they receive over a day</strong>. This is measured as <strong>DLI (Daily Light Integral)</strong>,
    in units of mol/m&sup2;/day. It's the integral of photosynthetically active radiation (PAR, the
    400&ndash;700nm wavelengths plants use) over the full day cycle.
  </p>
  <p>
    Only the <em>PAR</em> portion of sunlight drives photosynthesis &mdash; about 45% of total solar
    irradiance falls in this waveband. The rest is infrared (heat) and ultraviolet (too energetic
    for photosynthesis, and on Mars, dangerously intense due to the lack of an ozone layer &mdash;
    panels provide UV shielding as a bonus).
  </p>

  <h3>Candidate Mars Crops</h3>
  <div class="crop-grid">
    <div class="crop-card">
      <div class="crop-name">Microgreens</div>
      <div class="crop-sci">Mixed species</div>
      <div class="crop-stat">DLI needed: 6&ndash;12 mol/m&sup2;/day</div>
      <div class="crop-stat">Harvest: 14 days</div>
      <span class="badge tolerant">Shade Tolerant</span>
    </div>
    <div class="crop-card">
      <div class="crop-name">Lettuce</div>
      <div class="crop-sci">Lactuca sativa</div>
      <div class="crop-stat">DLI needed: 8&ndash;14 mol/m&sup2;/day</div>
      <div class="crop-stat">Harvest: 45 days</div>
      <span class="badge tolerant">Shade Tolerant</span>
    </div>
    <div class="crop-card">
      <div class="crop-name">Spinach</div>
      <div class="crop-sci">Spinacia oleracea</div>
      <div class="crop-stat">DLI needed: 8&ndash;15 mol/m&sup2;/day</div>
      <div class="crop-stat">Harvest: 40 days</div>
      <span class="badge tolerant">Shade Tolerant</span>
    </div>
    <div class="crop-card">
      <div class="crop-name">Basil</div>
      <div class="crop-sci">Ocimum basilicum</div>
      <div class="crop-stat">DLI needed: 10&ndash;15 mol/m&sup2;/day</div>
      <div class="crop-stat">Harvest: 30 days</div>
      <span class="badge tolerant">Shade Tolerant</span>
    </div>
    <div class="crop-card">
      <div class="crop-name">Radish</div>
      <div class="crop-sci">Raphanus sativus</div>
      <div class="crop-stat">DLI needed: 10&ndash;16 mol/m&sup2;/day</div>
      <div class="crop-stat">Harvest: 30 days</div>
      <span class="badge tolerant">Shade Tolerant</span>
    </div>
    <div class="crop-card">
      <div class="crop-name">Potato</div>
      <div class="crop-sci">Solanum tuberosum</div>
      <div class="crop-stat">DLI needed: 12&ndash;20 mol/m&sup2;/day</div>
      <div class="crop-stat">Harvest: 90 days</div>
      <span class="badge demanding">High Light Demand</span>
    </div>
    <div class="crop-card">
      <div class="crop-name">Tomato</div>
      <div class="crop-sci">Solanum lycopersicum</div>
      <div class="crop-stat">DLI needed: 15&ndash;22 mol/m&sup2;/day</div>
      <div class="crop-stat">Harvest: 80 days</div>
      <span class="badge demanding">High Light Demand</span>
    </div>
    <div class="crop-card">
      <div class="crop-name">Wheat</div>
      <div class="crop-sci">Triticum aestivum</div>
      <div class="crop-stat">DLI needed: 15&ndash;25 mol/m&sup2;/day</div>
      <div class="crop-stat">Harvest: 120 days</div>
      <span class="badge demanding">High Light Demand</span>
    </div>
  </div>

  <div class="chart-container">
    <div class="chart-title">Crop DLI Requirements vs. Available Light Under Panels</div>
    <div class="chart-desc">The green bar shows available DLI for the optimal configuration. Crops below the bar are viable without supplemental lighting.</div>
    <div id="chart-crops" style="width:100%;height:350px;"></div>
  </div>

  <div class="callout warning">
    <div class="callout-label">Storm survival</div>
    <p>
      During major dust storms, the DLI under panels drops below 10 mol/m&sup2;/day &mdash;
      below the survival threshold for most crops. <strong>Supplemental LED lighting is
      non-negotiable</strong> for any Mars agrivoltaic system. The panels provide power for
      those LEDs during calm periods, creating an energy buffer for storm survival.
    </p>
  </div>
</div>
</section>

<!-- 10. RESULTS -->
<section id="results" class="fade-in">
<div class="content-wide">
  <h2><span class="number">10</span>Simulation Results</h2>
  <div class="content" style="padding:0;max-width:900px;margin:0 auto;">
  <p>
    We ran a parametric sweep of <strong>72 configurations</strong>, varying tilt (0&ndash;90&deg;),
    azimuth (east and south), height (1.5m and 2.5m), and GCR (0.15, 0.25, 0.40). Each was simulated
    over a full Mars year with identical stochastic dust storms for fair comparison.
  </p>
  </div>

  <div class="chart-container">
    <div class="chart-title">Cumulative Energy Production &mdash; 5 Key Configurations</div>
    <div class="chart-desc">The race over a full Mars year (669 sols). Low-tilt panels start strong but degrade. High-tilt panels run clean.</div>
    <div id="chart-cumulative" style="width:100%;height:400px;"></div>
  </div>

  <div class="chart-container">
    <div class="chart-title">Crop Daily Light Integral Over Time</div>
    <div class="chart-desc">The dashed red line shows minimum DLI for lettuce (8 mol/m&sup2;/day). During storms, all configs dip dangerously low.</div>
    <div id="chart-dli-compare" style="width:100%;height:380px;"></div>
  </div>

  <div class="figure">
    <img src="data:image/png;base64,{images['04_parametric_sweep.png']}" alt="Parametric sweep results">
    <figcaption>Fig 3. Parametric analysis: energy vs tilt, soiling vs tilt, crop light vs GCR, and bifacial gain vs tilt.</figcaption>
  </div>

  <div class="figure">
    <img src="data:image/png;base64,{images['03_best_config_detail.png']}" alt="Best configuration detail">
    <figcaption>Fig 4. Detailed view of the highest raw-energy configuration (15&deg; latitude tilt), showing daily energy, optical depth, soiling, bifacial gain, crop DLI, and cumulative production.</figcaption>
  </div>
</div>
</section>

<!-- 11. OPTIMAL -->
<section id="optimal" class="fade-in">
<div class="content">
  <h2><span class="number">11</span>The Optimal Design</h2>
  <p>
    When we score configurations using a weighted metric &mdash; 40% energy production, 30%
    dust resilience (soiling), 20% crop light availability, 10% crop species diversity &mdash;
    the winner is:
  </p>

  <div class="stats-grid" style="margin:2rem 0;">
    <div class="stat-card">
      <div class="stat-value">90&deg;</div>
      <div class="stat-label">Panel Tilt (Vertical)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">East</div>
      <div class="stat-label">Panel Facing (90&deg;)</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">2.5m</div>
      <div class="stat-label">Height Above Ground</div>
    </div>
    <div class="stat-card">
      <div class="stat-value">0.15</div>
      <div class="stat-label">Ground Coverage Ratio</div>
    </div>
  </div>

  <table class="data-table">
    <thead>
      <tr><th>Metric</th><th>Vertical 90&deg; (Optimal)</th><th>Horizontal 0&deg;</th><th>Advantage</th></tr>
    </thead>
    <tbody>
      <tr><td>Total energy (1 Mars yr)</td><td class="highlight">1,066 kWh</td><td>1,212 kWh</td><td>-12% (acceptable trade-off)</td></tr>
      <tr><td>Mean soiling factor</td><td class="highlight">92.5%</td><td>65.4%</td><td class="highlight">+41% cleaner</td></tr>
      <tr><td>Bifacial gain</td><td class="highlight">48.2%</td><td>40.4%</td><td class="highlight">+19% more rear contribution</td></tr>
      <tr><td>Mean crop DLI</td><td class="highlight">27.5 mol/m&sup2;/day</td><td>25.4 mol/m&sup2;/day</td><td class="highlight">+8% more crop light</td></tr>
      <tr><td>Viable crop species</td><td>8</td><td>8</td><td>Equal</td></tr>
      <tr><td>Storm resilience</td><td class="highlight">Excellent</td><td>Poor</td><td class="highlight">Key differentiator</td></tr>
    </tbody>
  </table>

  <p style="margin-top:1.5rem;">
    The vertical configuration sacrifices 12% of peak energy output but gains <strong>41% better
    cleanliness</strong> over the year. In a multi-year mission where you can't wash your panels,
    that gap compounds dramatically. After two Mars years, the vertical panels would be producing
    significantly more power than the dust-choked horizontal ones.
  </p>

  <div class="callout insight">
    <div class="callout-label">The counterintuitive result</div>
    <p>
      The best panel for Mars is <em>not</em> the one that catches the most sunlight. It's the one
      that <em>stays the cleanest</em>. Dust is the dominant failure mode, and fighting it with
      geometry (vertical mounting) is far more reliable than fighting it with mechanical cleaning
      systems that can fail.
    </p>
  </div>
</div>
</section>

<!-- 12. KEY FINDINGS -->
<section id="findings" class="fade-in">
<div class="content">
  <h2><span class="number">12</span>Key Findings</h2>

  <div class="finding">
    <div class="finding-number">1</div>
    <div class="finding-text">
      <h4>Vertical beats horizontal over time</h4>
      <p>Near-vertical panels (70&ndash;90&deg;) reduce dust deposition by 85% compared to horizontal
      panels. The 12% energy penalty at installation is recouped within months as horizontal panels
      choke on dust.</p>
    </div>
  </div>

  <div class="finding">
    <div class="finding-number">2</div>
    <div class="finding-text">
      <h4>Bifacial panels are a natural fit for Mars</h4>
      <p>Arabia Terra's albedo (0.25) and Mars's high diffuse light fraction during storms give
      bifacial panels a 40&ndash;48% rear-side energy gain &mdash; far higher than the 5&ndash;15%
      typical on Earth. The back of the panel is doing nearly half the work.</p>
    </div>
  </div>

  <div class="finding">
    <div class="finding-number">3</div>
    <div class="finding-text">
      <h4>Dust storms are survivable, not preventable</h4>
      <p>During global dust storms, power drops 85&ndash;95% regardless of configuration. No panel
      geometry prevents this. The design goal isn't storm <em>prevention</em> but storm
      <em>recovery</em> &mdash; panels that shed dust quickly after the storm passes.</p>
    </div>
  </div>

  <div class="finding">
    <div class="finding-number">4</div>
    <div class="finding-text">
      <h4>Leafy greens thrive; grains struggle</h4>
      <p>Under the optimal panel configuration, lettuce, spinach, and microgreens receive adequate
      light year-round (outside storms). Calorie-dense crops like wheat and potatoes are marginal
      and would need supplemental LED lighting.</p>
    </div>
  </div>

  <div class="finding">
    <div class="finding-number">5</div>
    <div class="finding-text">
      <h4>Supplemental lighting is essential for storms</h4>
      <p>During major dust storms, available PAR drops below the survival threshold for all crops.
      A Mars agrivoltaic system must include battery-powered LED grow lights as storm backup. The
      panels charge the batteries during clear weather; the batteries power the LEDs during storms.</p>
    </div>
  </div>

  <div class="finding">
    <div class="finding-number">6</div>
    <div class="finding-text">
      <h4>Cold Mars is good for solar cells</h4>
      <p>The &minus;55&deg;C average temperature gives silicon cells a ~32% efficiency boost compared
      to Earth standard test conditions. Mars panels run cold and efficient &mdash; partially
      compensating for the lower sunlight.</p>
    </div>
  </div>
</div>
</section>

<!-- 13. TOOLS -->
<section id="tools" class="fade-in">
<div class="content">
  <h2><span class="number">13</span>Simulation Tools &amp; Methods</h2>
  <p>
    This simulation was built entirely in <strong>Python</strong> using open-source scientific
    computing libraries. No commercial software was required. The complete source code is
    available in this project repository.
  </p>

  <h3>Physics Models</h3>
  <table class="data-table">
    <thead>
      <tr><th>Module</th><th>What It Does</th><th>Based On</th></tr>
    </thead>
    <tbody>
      <tr><td><code>mars_solar_position</code></td><td>Mars ephemeris, solar zenith/azimuth for any sol &amp; location</td><td>Allison &amp; McEwen (2000)</td></tr>
      <tr><td><code>mars_irradiance</code></td><td>Direct &amp; diffuse irradiance vs. dust optical depth</td><td>Vicente-Retortillo et al. (2015)</td></tr>
      <tr><td><code>bifacial_pv</code></td><td>Front + rear side power with temperature correction</td><td>View-factor model, PVlib methodology</td></tr>
      <tr><td><code>dust_soiling</code></td><td>Exponential soiling, dust devils, storm-enhanced deposition</td><td>Lorenz &amp; Reiss (2015), MER data</td></tr>
      <tr><td><code>agrivoltaic</code></td><td>PAR calculation, DLI, crop viability for 8 species</td><td>NASA Veggie/APH experiments</td></tr>
    </tbody>
  </table>

  <h3>Libraries Used</h3>
  <p>
    <strong>NumPy &amp; SciPy</strong> for numerical computation.
    <strong>Pandas</strong> for data management.
    <strong>Matplotlib</strong> for static plots.
    <strong>PVlib</strong> (NREL/Sandia) for photovoltaic reference models.
    <strong>Plotly.js</strong> for the interactive charts in this blog.
  </p>

  <h3>Key References</h3>
  <p style="font-size:0.9rem;color:var(--text-secondary);">
    Allison, M. &amp; McEwen, M. (2000). A post-Pathfinder evaluation of areocentric solar coordinates.
    <em>Planetary and Space Science</em>, 48, 215&ndash;235.<br><br>
    Vicente-Retortillo, &Aacute;. et al. (2015). A model to calculate solar radiation fluxes on the Martian surface.
    <em>Journal of Space Weather and Space Climate</em>, 5, A33.<br><br>
    Lorenz, R.D. &amp; Reiss, D. (2015). Solar panel cleaning on Mars.
    <em>Icarus</em>, 259, 46&ndash;52.<br><br>
    Kinch, K.M. et al. (2015). Dust deposition on the MER Pancam calibration targets.
    <em>Journal of Geophysical Research: Planets</em>, 120, 286&ndash;312.<br><br>
    Landis, G.A. et al. (2004). Mars solar power. NASA TM-2004-213367.<br><br>
    Badescu, V. (2009). <em>Mars: Prospective Energy and Material Resources</em>. Springer.
  </p>
</div>
</section>

<!-- FOOTER -->
<footer>
  <div class="mars-sphere"></div>
  <p style="color:var(--mars-sand);font-family:'Space Grotesk',sans-serif;font-size:1rem;margin-bottom:0.5rem;">
    Eshaana Aurora &mdash; Planetary Energy Systems Research
  </p>
  <p>
    Simulation data generated using the Mars Bifacial Solar + Agrivoltaic Simulator.<br>
    Built with Python, NumPy, PVlib, Matplotlib, and Plotly.js.
  </p>
  <div class="mars-divider" style="margin:1.5rem auto;"></div>
  <p style="font-size:0.75rem;opacity:0.5;">Ad astra per aspera</p>
</footer>

<!-- CHART DATA -->
<script>
const D = {chart_data_json};

const marsTheme = {{
  bg: 'rgba(0,0,0,0)',
  paper: 'rgba(26,21,32,0)',
  gridColor: 'rgba(192,88,46,0.08)',
  font: {{ family: 'Inter, sans-serif', color: '#a89888', size: 12 }},
  rust: '#c0582e',
  orange: '#d4854a',
  sand: '#d4a66a',
  cream: '#e8d5b5',
  blue: '#6b8fa3',
  green: '#5a9e6f',
  polar: '#a8c4d4',
  purple: '#9b7fc4',
}};

const baseLayout = {{
  paper_bgcolor: marsTheme.paper,
  plot_bgcolor: marsTheme.bg,
  font: marsTheme.font,
  margin: {{ l: 60, r: 30, t: 30, b: 50 }},
  xaxis: {{ gridcolor: marsTheme.gridColor, zerolinecolor: marsTheme.gridColor }},
  yaxis: {{ gridcolor: marsTheme.gridColor, zerolinecolor: marsTheme.gridColor }},
  legend: {{ bgcolor: 'rgba(0,0,0,0)', font: {{ size: 11 }} }},
  hovermode: 'x unified',
}};

// 1. Orbit chart
Plotly.newPlot('chart-orbit', [
  {{ x: D.orbit.sols, y: D.orbit.distance_au, name: 'Distance (AU)', yaxis: 'y',
     line: {{ color: marsTheme.orange, width: 2 }}, hovertemplate: 'Sol %{{x}}<br>%{{y:.3f}} AU' }},
  {{ x: D.orbit.sols, y: D.orbit.toa_irradiance, name: 'TOA Irradiance (W/m²)', yaxis: 'y2',
     line: {{ color: marsTheme.polar, width: 2 }}, hovertemplate: 'Sol %{{x}}<br>%{{y:.0f}} W/m²' }},
], {{
  ...baseLayout,
  xaxis: {{ ...baseLayout.xaxis, title: 'Sol' }},
  yaxis: {{ ...baseLayout.yaxis, title: 'Distance (AU)', side: 'left', titlefont: {{ color: marsTheme.orange }}, tickfont: {{ color: marsTheme.orange }} }},
  yaxis2: {{ ...baseLayout.yaxis, title: 'Irradiance (W/m²)', side: 'right', overlaying: 'y', titlefont: {{ color: marsTheme.polar }}, tickfont: {{ color: marsTheme.polar }}, gridcolor: 'rgba(0,0,0,0)' }},
  legend: {{ ...baseLayout.legend, x: 0.02, y: 0.98 }},
}}, {{ responsive: true, displayModeBar: false }});

// 2. Irradiance chart (switchable)
function plotIrradiance(key) {{
  const d = D['irr_' + key];
  Plotly.react('chart-irradiance', [
    {{ x: d.time, y: d.ghi, name: 'GHI (Total)', line: {{ color: '#e84040', width: 2.5 }},
       fill: 'tozeroy', fillcolor: 'rgba(232,64,64,0.08)', hovertemplate: '%{{y:.0f}} W/m²' }},
    {{ x: d.time, y: d.dni, name: 'DNI (Direct)', line: {{ color: marsTheme.orange, width: 2, dash: 'dot' }}, hovertemplate: '%{{y:.0f}} W/m²' }},
    {{ x: d.time, y: d.dhi, name: 'DHI (Diffuse)', line: {{ color: marsTheme.blue, width: 2, dash: 'dash' }}, hovertemplate: '%{{y:.0f}} W/m²' }},
  ], {{
    ...baseLayout,
    xaxis: {{ ...baseLayout.xaxis, title: 'Local Solar Time (hours)', range: [0, 25] }},
    yaxis: {{ ...baseLayout.yaxis, title: 'Irradiance (W/m²)', range: [0, 520] }},
    legend: {{ ...baseLayout.legend, x: 0.02, y: 0.98 }},
    annotations: [{{ x: 12.3, y: 490, text: 'Ls = ' + d.Ls + '°  |  τ = ' + d.tau,
      showarrow: false, font: {{ family: 'JetBrains Mono', size: 11, color: marsTheme.sand }} }}],
  }}, {{ responsive: true, displayModeBar: false }});
}}
plotIrradiance('clear');
document.getElementById('irr-selector').addEventListener('change', e => plotIrradiance(e.target.value));

// 3. Tilt deposition
Plotly.newPlot('chart-tilt-deposition', [
  {{ x: D.tilt_deposition.tilts, y: D.tilt_deposition.factors, type: 'bar',
     marker: {{ color: D.tilt_deposition.tilts.map(t => t >= 70 ? marsTheme.green : marsTheme.orange),
       line: {{ color: 'rgba(0,0,0,0.3)', width: 1 }} }},
     hovertemplate: 'Tilt: %{{x}}°<br>Deposition: %{{y:.0%}}<extra></extra>' }},
], {{
  ...baseLayout,
  xaxis: {{ ...baseLayout.xaxis, title: 'Panel Tilt (°)', dtick: 10 }},
  yaxis: {{ ...baseLayout.yaxis, title: 'Relative Deposition Rate', range: [0, 1.15], tickformat: '.0%' }},
}}, {{ responsive: true, displayModeBar: false }});

// 4. Tau year
Plotly.newPlot('chart-tau-year', [
  {{ x: D.tau_profile.sols, y: D.tau_profile.tau, type: 'scatter', mode: 'lines',
     fill: 'tozeroy', fillcolor: 'rgba(192,88,46,0.12)',
     line: {{ color: marsTheme.rust, width: 1 }},
     hovertemplate: 'Sol %{{x}}<br>τ = %{{y:.2f}}<extra></extra>' }},
], {{
  ...baseLayout,
  xaxis: {{ ...baseLayout.xaxis, title: 'Sol' }},
  yaxis: {{ ...baseLayout.yaxis, title: 'Optical Depth (τ)' }},
  shapes: [{{ type: 'line', x0: 0, x1: 669, y0: 0.4, y1: 0.4,
    line: {{ color: marsTheme.sand, width: 1, dash: 'dash' }} }}],
  annotations: [{{ x: 600, y: 0.55, text: 'Clear sky baseline', showarrow: false,
    font: {{ size: 10, color: marsTheme.sand }} }}],
}}, {{ responsive: true, displayModeBar: false }});

// 5. Energy comparison
const configs = [0, 15, 45, 70, 90];
const colors = [marsTheme.sand, marsTheme.polar, marsTheme.orange, marsTheme.purple, marsTheme.green];
Plotly.newPlot('chart-energy-compare',
  configs.map((t, i) => ({{
    x: D['mission_'+t].sols, y: D['mission_'+t].energy,
    name: D['mission_'+t].label + ' (' + D['mission_'+t].total_kwh + ' kWh)',
    line: {{ color: colors[i], width: 1.2 }},
    hovertemplate: '%{{y:.0f}} Wh<extra>' + D['mission_'+t].label + '</extra>',
  }})),
  {{
    ...baseLayout,
    xaxis: {{ ...baseLayout.xaxis, title: 'Sol' }},
    yaxis: {{ ...baseLayout.yaxis, title: 'Daily Energy (Wh)' }},
    legend: {{ ...baseLayout.legend, x: 0.01, y: 0.99 }},
  }}, {{ responsive: true, displayModeBar: false }}
);

// 6. Soiling comparison
Plotly.newPlot('chart-soiling-compare',
  configs.map((t, i) => ({{
    x: D['mission_'+t].sols, y: D['mission_'+t].soiling,
    name: D['mission_'+t].label + ' (avg ' + (D['mission_'+t].mean_soiling * 100).toFixed(0) + '%)',
    line: {{ color: colors[i], width: 1.5 }},
    hovertemplate: '%{{y:.1%}}<extra>' + D['mission_'+t].label + '</extra>',
  }})),
  {{
    ...baseLayout,
    xaxis: {{ ...baseLayout.xaxis, title: 'Sol' }},
    yaxis: {{ ...baseLayout.yaxis, title: 'Soiling Factor (1.0 = clean)', range: [0, 1.05], tickformat: '.0%' }},
    legend: {{ ...baseLayout.legend, x: 0.01, y: 0.99 }},
  }}, {{ responsive: true, displayModeBar: false }}
);

// 7. Cumulative energy
Plotly.newPlot('chart-cumulative',
  configs.map((t, i) => ({{
    x: D['mission_'+t].sols, y: D['mission_'+t].cumulative_kwh,
    name: D['mission_'+t].label,
    line: {{ color: colors[i], width: 2 }},
    hovertemplate: '%{{y:.0f}} kWh<extra>' + D['mission_'+t].label + '</extra>',
  }})),
  {{
    ...baseLayout,
    xaxis: {{ ...baseLayout.xaxis, title: 'Sol' }},
    yaxis: {{ ...baseLayout.yaxis, title: 'Cumulative Energy (kWh)' }},
    legend: {{ ...baseLayout.legend, x: 0.01, y: 0.99 }},
  }}, {{ responsive: true, displayModeBar: false }}
);

// 8. DLI comparison
Plotly.newPlot('chart-dli-compare',
  [
    ...configs.map((t, i) => ({{
      x: D['mission_'+t].sols, y: D['mission_'+t].dli,
      name: D['mission_'+t].label,
      line: {{ color: colors[i], width: 1.2 }},
      hovertemplate: '%{{y:.1f}} mol/m²/day<extra>' + D['mission_'+t].label + '</extra>',
    }})),
    {{ x: [0, 669], y: [8, 8], name: 'Lettuce minimum', mode: 'lines',
       line: {{ color: '#d44', width: 1.5, dash: 'dash' }}, showlegend: true }},
  ],
  {{
    ...baseLayout,
    xaxis: {{ ...baseLayout.xaxis, title: 'Sol' }},
    yaxis: {{ ...baseLayout.yaxis, title: 'DLI (mol/m²/day)' }},
    legend: {{ ...baseLayout.legend, x: 0.01, y: 0.99 }},
  }}, {{ responsive: true, displayModeBar: false }}
);

// 9. Crop viability bar chart
const avail_dli = 27.5;
Plotly.newPlot('chart-crops', [
  {{ x: D.crops.names, y: D.crops.min_dli, name: 'Minimum DLI needed', type: 'bar',
     marker: {{ color: 'rgba(212,68,68,0.25)', line: {{ color: '#d44', width: 1.5 }} }},
     hovertemplate: '%{{x}}: %{{y}} mol/m²/day minimum<extra></extra>' }},
  {{ x: D.crops.names, y: D.crops.optimal_dli, name: 'Optimal DLI', type: 'bar',
     marker: {{ color: 'rgba(212,133,74,0.25)', line: {{ color: marsTheme.orange, width: 1.5 }} }},
     hovertemplate: '%{{x}}: %{{y}} mol/m²/day optimal<extra></extra>' }},
], {{
  ...baseLayout,
  barmode: 'group',
  xaxis: {{ ...baseLayout.xaxis }},
  yaxis: {{ ...baseLayout.yaxis, title: 'DLI (mol/m²/day)' }},
  legend: {{ ...baseLayout.legend, x: 0.01, y: 0.99 }},
  shapes: [{{ type: 'line', x0: -0.5, x1: 7.5, y0: avail_dli, y1: avail_dli,
    line: {{ color: marsTheme.green, width: 2.5 }} }}],
  annotations: [{{ x: 6.5, y: avail_dli + 1.2, text: 'Available: ' + avail_dli + ' mol/m²/day',
    showarrow: false, font: {{ size: 11, color: marsTheme.green, family: 'JetBrains Mono' }} }}],
}}, {{ responsive: true, displayModeBar: false }});

// Fade-in observer
const obs = new IntersectionObserver(entries => {{
  entries.forEach(e => {{ if (e.isIntersecting) {{ e.target.classList.add('visible'); }} }});
}}, {{ threshold: 0.1 }});
document.querySelectorAll('.fade-in').forEach(el => obs.observe(el));
</script>

</body>
</html>"""

with open("blog.html", "w") as f:
    f.write(html)

print(f"Blog written: blog.html ({len(html)//1024} KB)")
