# ZoneNews — Product Strategy & MVP Blueprint

**A living news map of New York City**
*Confidential — Founder Strategy Document*
*March 2026*

---

## 1. Executive Summary

ZoneNews is a map-first mobile news app that gives Gen Z and millennials a spatial, visual relationship with their city's news. Users open the app and see an interactive map of NYC, with neighborhoods lighting up based on story activity. Tap a zone, get AI-summarized news bites about what's happening right there. Follow the zones you care about — where you live, work, and hang out — and get breaking alerts when news drops in your world.

**Core thesis:** Local news is dying, but local curiosity isn't. ZoneNews fills the gap between dead newspapers and national noise by making city news spatial, snackable, and personal.

**Phase 1 (V1):** Utility-first — curated, AI-summarized geo-news on a map
**Phase 2 (V1.5):** Social layer — friends post, react, and discuss on the map
**Phase 3 (V2):** Community — zone-based identity, local reporter network, events

---

## 2. NYC News Source List & Ingestion Strategy

### 2.1 Tier 1: Primary Local Sources (High Priority)

These are the backbone of the content pipeline. They produce consistent, neighborhood-level NYC coverage.

| Source | Coverage Focus | Feed Type | Estimated Volume | Notes |
|--------|---------------|-----------|-----------------|-------|
| **Gothamist** | Citywide, neighborhood features | RSS, web scrape | 15-25 articles/day | Best local voice for target demo |
| **THE CITY** | Civic, housing, transit, accountability | RSS | 10-15 articles/day | Nonprofit, strong investigative |
| **Patch NYC** | Hyperlocal by neighborhood | RSS per patch | 20-40 articles/day | Already geo-tagged by area |
| **amNewYork Metro** | Commuter news, transit, events | RSS, web scrape | 10-20 articles/day | Transit-heavy, good for commuter zones |
| **Brooklyn Paper / QNS / Bronx Times** | Borough-specific | RSS | 5-10 each/day | Community papers, strong local color |
| **City Limits** | Housing, inequality, policy | RSS | 3-5 articles/day | Deep policy coverage |
| **Hell Gate** | NYC politics, culture, accountability | RSS | 5-8 articles/day | Great tone for younger audience |
| **Streetsblog NYC** | Transit, bikes, pedestrian safety | RSS | 3-5 articles/day | Passionate niche, strong community |
| **Bklyner** | Brooklyn neighborhoods | RSS | 3-5 articles/day | Very hyperlocal |
| **West Side Rag / EV Grieve** | Neighborhood blogs | RSS | 2-5 each/day | Ultra-local Manhattan coverage |

### 2.2 Tier 2: Major Metro Sources (Selective Ingestion)

These produce high volume but need filtering for NYC-local relevance.

| Source | Strategy | Feed Type |
|--------|----------|-----------|
| **NY Post** | Filter for NYC metro section only | RSS + section filter |
| **NY Daily News** | NYC crime, sports, transit stories | RSS + section filter |
| **New York Times Metro** | Metro section only, skip national | RSS metro feed |
| **PIX11 / NY1 / ABC7 / NBC4** | Local TV — breaking news, weather, traffic | RSS, possible API |
| **Spectrum News NY1** | 24/7 NYC news | Web scrape |
| **WNYC / Gothamist Radio** | Transcripts of local segments | RSS |

### 2.3 Tier 3: Niche & Community Sources

| Source | Coverage | Notes |
|--------|----------|-------|
| **Eater NY** | Restaurant openings/closings by neighborhood | Great "what's new in my zone" content |
| **Curbed / The Infatuation** | Real estate, lifestyle | Geo-relevant lifestyle |
| **NYC subreddits** | r/nyc, r/brooklyn, r/astoria, etc. | Community signal, not primary source |
| **NYC gov press releases** | Official city announcements | nyc.gov RSS, reliably geo-tagged |
| **Community Board agendas** | Hyperlocal civic actions | Web scrape, monthly cadence |
| **MTA alerts** | Service changes by line/station | MTA API |
| **311 data** | Complaints, issues by location | NYC Open Data API |
| **NYPD CompStat** | Crime stats by precinct | Public data, weekly |

### 2.4 Ingestion Architecture

```
┌─────────────────────────────────────────────────┐
│                SOURCE LAYER                      │
│  RSS Feeds → Scraper Workers → API Connectors    │
└───────────────┬─────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────┐
│              PROCESSING PIPELINE                 │
│                                                  │
│  1. Deduplication (title + URL hash)             │
│  2. Geo-tagging (NLP + rules engine)             │
│  3. AI Summarization (Claude API)                │
│  4. Category tagging (crime, transit, food, etc.)│
│  5. Zone assignment (map to ~35 NYC zones)       │
│  6. Quality scoring (source tier + relevance)    │
└───────────────┬─────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────┐
│              CONTENT STORE                       │
│                                                  │
│  Story {                                         │
│    id, title, ai_summary, source, source_url,    │
│    zones: [zone_ids], category, published_at,    │
│    quality_score, breaking: bool,                │
│    image_url, source_tier                        │
│  }                                               │
└─────────────────────────────────────────────────┘
```

### 2.5 Geo-Tagging Strategy

This is the hardest and most important part of the pipeline. A story about "a fire on Atlantic Avenue in Bed-Stuy" needs to be tagged to Bed-Stuy, not just "Brooklyn."

**Approach (layered):**

1. **Source-level tagging** — Patch articles are already tagged. Borough papers have implicit zones.
2. **Headline/body NLP** — Extract location entities (streets, landmarks, neighborhoods) using spaCy + a custom NYC gazetteer
3. **NYC gazetteer** — Build a lookup of ~5,000 NYC landmarks, streets, intersections mapped to zones
4. **Fallback: LLM classification** — For ambiguous stories, ask Claude: "Which NYC neighborhoods does this story relate to? Pick from: [zone list]"
5. **Multi-zone assignment** — Some stories (like MTA service changes) span multiple zones

**Expected accuracy target:** 85%+ correct zone assignment at launch, improving to 95% with feedback loop.

### 2.6 AI Summarization Prompt Design

Each ingested article gets summarized by Claude into a "news bite."

**Target format:**
- **Headline:** 8-12 words, punchy, no clickbait
- **Summary:** 2-3 sentences, key facts only, neutral tone
- **Why it matters:** 1 sentence connecting to daily life (optional, for longer stories)

**Example output:**
> **New Protected Bike Lane Coming to Queens Blvd**
> The DOT announced a 2-mile protected bike lane along Queens Boulevard from Woodhaven to Sunnyside, starting construction in April. The project was fought for by local cycling advocates after three cyclist deaths on the corridor since 2022. Expect lane closures on the south side during construction through summer.

**Cost estimate:** At ~$0.003/summary (Claude Haiku) × 150 articles/day = ~$0.45/day = ~$14/month. Very manageable.

---

## 3. Product Specification — V1 MVP

### 3.1 Zone Taxonomy (NYC)

~35 zones balancing granularity with content density:

**Manhattan (10):**
Lower Manhattan/FiDi, Chinatown/LES, East Village/NoHo, West Village/SoHo, Chelsea/Flatiron, Midtown, UWS, UES, Harlem, Washington Heights/Inwood

**Brooklyn (9):**
Williamsburg/Greenpoint, DUMBO/Brooklyn Heights, Park Slope/Gowanus, Bed-Stuy, Crown Heights/Prospect Heights, Bushwick, Sunset Park/Bay Ridge, Flatbush/Ditmas, Coney Island/Brighton Beach

**Queens (7):**
Astoria, LIC/Sunnyside, Jackson Heights/Elmhurst, Flushing, Forest Hills/Rego Park, Jamaica, Rockaway

**Bronx (5):**
South Bronx/Mott Haven, Fordham/Belmont, Riverdale/Kingsbridge, Pelham Bay/Throgs Neck, Co-op City/Baychester

**Staten Island (2):**
North Shore, South Shore

**Citywide (1):**
Stories affecting all of NYC (MTA systemwide, mayoral, weather)

**Meta-zones (for filtering):**
Each borough is also a meta-zone so users can follow "all of Brooklyn."

### 3.2 Core Screens & User Flows

#### Screen 1: The Map (Home)

```
┌──────────────────────────────┐
│  ☰  ZoneNews     🔔  👤     │
│                              │
│  ┌──────────────────────┐    │
│  │                      │    │
│  │    [Interactive NYC   │    │
│  │     Map with zones    │    │
│  │     colored by        │    │
│  │     activity level]   │    │
│  │                      │    │
│  │   🔴 3 stories       │    │
│  │   🟡 1 story         │    │
│  │   ⚪ no stories today │    │
│  │                      │    │
│  └──────────────────────┘    │
│                              │
│  ── My Zones ──────────────  │
│  📍 Astoria (4 new)          │
│  📍 Williamsburg (2 new)     │
│  📍 Midtown (7 new)          │
│                              │
│  ── Breaking ──────────────  │
│  🔴 MTA: L train delays...  │
│                              │
│  ────────────────────────    │
│  🗺️ Map    📰 Feed    👥 (v2)│
└──────────────────────────────┘
```

**Behaviors:**
- Map renders on open with zones colored by story density (red = hot, yellow = moderate, gray = quiet)
- Zones the user follows have a subtle border/glow
- Tap a zone → opens Zone Feed (Screen 2)
- "My Zones" section below map shows followed zones with unread counts
- Breaking news banner at bottom pulses for urgent stories
- Pinch to zoom, pan around NYC

#### Screen 2: Zone Feed

```
┌──────────────────────────────┐
│  ← Astoria            ⭐ ☰  │
│  12 stories today            │
│                              │
│  ┌──────────────────────┐    │
│  │ 📰 New Protected      │    │
│  │ Bike Lane on Steinway │    │
│  │                       │    │
│  │ DOT plans a protected │    │
│  │ lane from Astoria Blvd│    │
│  │ to 30th Ave. Start... │    │
│  │                       │    │
│  │ Gothamist · 2h · 🔗   │    │
│  └──────────────────────┘    │
│                              │
│  ┌──────────────────────┐    │
│  │ 🍕 Beloved Ditmars     │    │
│  │ Bakery Closing After  │    │
│  │ 40 Years              │    │
│  │ ...                   │    │
│  │ Eater NY · 5h · 🔗    │    │
│  └──────────────────────┘    │
│                              │
│  [more story cards...]       │
│                              │
│  ────────────────────────    │
│  🗺️ Map    📰 Feed    👥 (v2)│
└──────────────────────────────┘
```

**Behaviors:**
- Scrollable list of AI-summarized story cards for that zone
- Each card shows: AI headline, 2-3 sentence summary, source name, time ago, link out icon
- Tap card → expands to full summary + "Read Original" link (opens in-app browser)
- Star icon to follow/unfollow zone
- Category filter pills at top (All | Transit | Food | Safety | Politics | Culture)
- Pull to refresh

#### Screen 3: Story Detail (Expanded Card)

```
┌──────────────────────────────┐
│  ← Back                     │
│                              │
│  New Protected Bike Lane     │
│  Coming to Steinway Street   │
│                              │
│  Astoria · Transit · 2h ago  │
│                              │
│  The DOT announced a new     │
│  protected bike lane along   │
│  Steinway Street from        │
│  Astoria Blvd to 30th Ave.   │
│  Construction begins in      │
│  April and will include      │
│  parking-protected lanes     │
│  on both sides.              │
│                              │
│  The project follows years   │
│  of advocacy by local        │
│  cycling groups after        │
│  several accidents on the    │
│  corridor.                   │
│                              │
│  📎 Read Original Article    │
│     via Gothamist            │
│                              │
│  ── Also in Astoria ──────   │
│  [related story cards]       │
│                              │
└──────────────────────────────┘
```

#### Screen 4: Onboarding

```
Flow:
1. "Welcome to ZoneNews" → Brief value prop animation
   (map zooms into NYC, zones light up)

2. "Where's your world?" → Interactive map
   - "Tap the zones you care about"
   - Suggested: "Where do you live?" "Where do you work?"
   - Minimum 2 zones to proceed

3. "What matters to you?" → Category toggles
   - Transit & Commuting
   - Food & Nightlife
   - Safety & Crime
   - Housing & Real Estate
   - Politics & Policy
   - Culture & Events
   - Default: all on

4. "Stay in the know" → Push notification permission
   - "Get alerts when breaking news hits your zones"
   - Show example notification

5. → Land on Map (home) with followed zones highlighted
```

#### Screen 5: Notifications Center

```
┌──────────────────────────────┐
│  ← Notifications             │
│                              │
│  TODAY                       │
│  🔴 BREAKING: Water main     │
│  break on Atlantic Ave...    │
│  Bed-Stuy · 23 min ago      │
│                              │
│  📰 Your morning briefing:   │
│  14 new stories across your  │
│  5 zones                     │
│  8:00 AM                     │
│                              │
│  YESTERDAY                   │
│  📰 New ramen spot opening   │
│  in Williamsburg...          │
│  Williamsburg · Food         │
│                              │
└──────────────────────────────┘
```

### 3.3 Push Notification Strategy

| Type | Trigger | Frequency Cap | Example |
|------|---------|---------------|---------|
| **Breaking** | Story scored as breaking in a followed zone | Max 5/day | "🔴 L train suspended between 14th St and Lorimer" |
| **Morning Briefing** | Daily digest at user's chosen time | 1/day | "☀️ Good morning! 12 new stories across your zones" |
| **Trending Zone** | A followed zone has 3+ stories in 2 hours | Max 2/day | "🔥 Astoria is buzzing — 4 stories in the last hour" |
| **Weekly Recap** | Sunday summary of top stories | 1/week | "📊 Your week in NYC: top stories from your zones" |

### 3.4 V1 Feature Boundary

| In V1 ✅ | NOT in V1 ❌ (V1.5+) |
|-----------|----------------------|
| Interactive NYC map | Friend posts on map |
| ~35 zones with story feeds | Comments/discussion |
| AI-summarized news bites | User accounts beyond basic auth |
| Follow zones | Social graph / friend connections |
| Push notifications (breaking + digest) | Reactions/emoji on stories |
| Category filtering | User-generated content |
| Link out to original articles | In-app article reading |
| Onboarding flow | Personalization algorithm |
| Basic analytics | Bookmarks/save for later |

---

## 4. Technical Architecture — V1 MVP

### 4.1 System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENT (iOS)                          │
│                                                              │
│  SwiftUI + MapKit                                            │
│  ├── Map View (MKMapView with custom overlays)               │
│  ├── Zone Feed View (LazyVStack of story cards)              │
│  ├── Story Detail View                                       │
│  └── Push Notification Handler (APNs)                        │
│                                                              │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTPS / REST API
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                      API SERVER                              │
│                                                              │
│  Framework: FastAPI (Python) or Express (Node.js)            │
│  Hosted on: Railway / Render / Fly.io (start cheap)          │
│                                                              │
│  Endpoints:                                                  │
│  GET  /zones                    → list zones + story counts  │
│  GET  /zones/{id}/stories       → stories for a zone         │
│  GET  /stories/{id}             → full story detail           │
│  GET  /stories/breaking         → current breaking stories    │
│  POST /users                    → create user (anon or auth)  │
│  PUT  /users/{id}/zones         → update followed zones       │
│  POST /users/{id}/device-token  → register APNs token         │
│  GET  /feed                     → personalized feed (my zones)│
│                                                              │
└────────────────────────┬────────────────────────────────────┘
                         │
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  PostgreSQL  │ │    Redis     │ │   S3/R2      │
│              │ │              │ │              │
│ Stories      │ │ Zone story   │ │ Map tile     │
│ Zones        │ │ counts cache │ │ overlays     │
│ Users        │ │ Breaking     │ │ Story images │
│ Follows      │ │ story queue  │ │              │
│ Device tokens│ │              │ │              │
└──────────────┘ └──────────────┘ └──────────────┘

          ▲
          │
┌─────────┴───────────────────────────────────────────────────┐
│                  INGESTION WORKERS                            │
│                                                              │
│  Cron-based (every 15 min):                                  │
│  1. RSS Fetcher → polls ~40 RSS feeds                        │
│  2. Dedup Engine → title similarity + URL matching            │
│  3. Geo-Tagger → spaCy NER + NYC gazetteer + LLM fallback   │
│  4. Summarizer → Claude API (Haiku for speed + cost)         │
│  5. Scorer → breaking detection + quality scoring             │
│  6. Publisher → writes to Postgres, invalidates Redis cache   │
│  7. Notifier → triggers APNs for breaking stories             │
│                                                              │
│  Hosted on: same server as API (start simple)                │
│  Or: Temporal / Celery for more robust task queuing           │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 Tech Stack Recommendation

| Layer | Technology | Why |
|-------|-----------|-----|
| **iOS Client** | SwiftUI + MapKit | Native map performance, best UX |
| **API Server** | FastAPI (Python) | Fast to build, great async, you probably know Python |
| **Database** | PostgreSQL (via Supabase or Neon) | Free tier, PostGIS for geo queries, proven |
| **Cache** | Redis (Upstash) | Free tier, zone counts + breaking stories cache |
| **AI Summarization** | Claude API (Haiku) | Cheapest, fastest, high quality summaries |
| **NLP/Geo-tagging** | spaCy + custom gazetteer | Free, fast, offline NER |
| **Push Notifications** | APNs via Firebase or OneSignal | Free tier, handles delivery |
| **Hosting** | Railway or Fly.io | Cheap, easy deploys, good free tiers |
| **Storage** | Cloudflare R2 | Free egress, cheap storage |
| **Monitoring** | Sentry (free tier) | Crash reporting + error tracking |
| **Analytics** | PostHog or Mixpanel (free tier) | Event tracking, retention analysis |

### 4.3 Data Models

```
Zone {
  id: uuid
  name: string              -- "Astoria"
  slug: string              -- "astoria"
  borough: string           -- "Queens"
  boundary: GeoJSON         -- polygon for map rendering
  center_lat: float
  center_lng: float
  story_count_today: int    -- cached, updated by workers
}

Story {
  id: uuid
  title: string             -- AI-generated headline
  summary: string           -- AI-generated 2-3 sentence summary
  extended_summary: string  -- optional longer "why it matters"
  source_name: string       -- "Gothamist"
  source_url: string        -- link to original article
  source_tier: int          -- 1, 2, or 3
  image_url: string?        -- hero image if available
  category: enum            -- transit, food, safety, housing, politics, culture, other
  zones: [zone_id]          -- many-to-many
  is_breaking: bool
  quality_score: float      -- 0-1, used for ranking
  published_at: timestamp   -- original publish time
  ingested_at: timestamp
  expires_at: timestamp     -- auto-archive after 72h
}

User {
  id: uuid
  device_id: string         -- anonymous until auth
  apns_token: string?
  followed_zones: [zone_id]
  followed_categories: [string]
  notification_prefs: json
  created_at: timestamp
  last_active_at: timestamp
}
```

### 4.4 Map Rendering Strategy

**Option A: Custom MapKit Overlays (Recommended for V1)**
- Use MKPolygon overlays for each zone with fill color based on story density
- Lightweight, native performance
- Zone boundaries defined as GeoJSON, converted to MKPolygon on load
- Color scale: gray (0 stories) → yellow (1-2) → orange (3-5) → red (6+)
- Tap gesture recognizer on overlays to detect zone selection

**Option B: MapKit + SwiftUI Annotations (Simpler fallback)**
- Place annotation pins at zone centers with story count badges
- Less visual impact but much faster to implement
- Could be a good "week 1" approach before upgrading to polygons

**Recommended approach:** Start with Option B to get something working fast, then upgrade to Option A in week 4-5 when you've proven the interaction model works.

### 4.5 Cost Projections (Monthly, at Launch Scale)

| Item | Cost | Notes |
|------|------|-------|
| Claude API (Haiku) | ~$15 | ~150 articles/day × 30 days |
| Railway/Fly hosting | $0-5 | Free tier covers MVP |
| Supabase (Postgres) | $0 | Free tier: 500MB, 50K rows |
| Upstash (Redis) | $0 | Free tier: 10K commands/day |
| Cloudflare R2 | $0 | Free tier: 10GB storage |
| Apple Developer | $8.25 | $99/year |
| **Total** | **~$25-30/month** | Very bootstrappable |

At 10,000 users, costs scale to roughly $50-100/month. At 100,000 users, expect $300-500/month. The architecture is designed to stay cheap.

### 4.6 Key Technical Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Geo-tagging accuracy below 80% | Wrong stories in zones, kills trust | Build comprehensive gazetteer, use LLM fallback, add manual review queue |
| RSS feeds change/break | Content goes stale | Monitor feed health, alert on 0-story zones, have backup scraper |
| AI summaries hallucinate | Misinformation in a "news" app | Always link to source, include source name prominently, add disclaimer |
| MapKit performance with overlays | Janky map experience | Start with annotations, optimize polygon rendering, limit visible zones by zoom level |
| Apple App Store rejection | Delays launch | Ensure original content (summaries), proper attribution, no scraping ToS violations |
| Push notification fatigue | Users disable notifications, churn | Strict frequency caps, let users customize by zone and category |

---

## 5. 8-Week Build Timeline

### Weeks 1-2: Content Pipeline
- [ ] Define zone taxonomy (finalize ~35 zones with GeoJSON boundaries)
- [ ] Build RSS fetcher for Tier 1 sources (~15 feeds)
- [ ] Implement deduplication (title similarity + URL)
- [ ] Build NYC gazetteer (neighborhoods, landmarks, streets → zone mapping)
- [ ] Implement geo-tagging pipeline (spaCy + gazetteer + Claude fallback)
- [ ] Build Claude API summarization layer
- [ ] Set up PostgreSQL schema and ingestion workers
- [ ] Test pipeline end-to-end: RSS → tagged, summarized stories in DB
- **Milestone:** 100+ correctly geo-tagged, AI-summarized stories in database

### Weeks 3-4: Map & Core iOS
- [ ] Set up Xcode project (SwiftUI, MapKit, target iOS 17+)
- [ ] Build map home screen with zone annotations (story count badges)
- [ ] Implement zone tap → zone feed view
- [ ] Build story card component (headline, summary, source, time)
- [ ] Build story detail view with "Read Original" link
- [ ] Implement API client (zones, stories endpoints)
- [ ] Basic local caching for offline resilience
- **Milestone:** Can open app, see NYC map, tap zones, read stories

### Weeks 5-6: Personalization & Alerts
- [ ] Build onboarding flow (zone selection, category prefs)
- [ ] Implement user model + followed zones storage
- [ ] Build "My Zones" section on home screen
- [ ] Implement personalized feed endpoint
- [ ] Set up APNs integration
- [ ] Build breaking news detection in pipeline
- [ ] Implement push notifications (breaking + morning digest)
- [ ] Upgrade map to polygon overlays (colored by density)
- **Milestone:** Personalized experience with working push notifications

### Weeks 7-8: Polish & Beta
- [ ] Category filter pills on zone feeds
- [ ] Pull-to-refresh, loading states, error handling
- [ ] Empty states for quiet zones
- [ ] App icon, splash screen, visual polish
- [ ] Instrument analytics (PostHog/Mixpanel)
- [ ] TestFlight distribution
- [ ] Recruit 50-100 beta testers (friends, NYC Reddit, local Twitter)
- [ ] Monitor retention, daily opens, zone engagement
- **Milestone:** TestFlight beta live with 50+ users, tracking key metrics

---

## 6. Success Metrics — What to Measure

### North Star Metric
**Daily Active Users who view 2+ zone feeds per session**
(This means they're exploring, not just glancing)

### Key Metrics to Track

| Metric | Target (Week 1) | Target (Month 1) | Why It Matters |
|--------|-----------------|-------------------|----------------|
| DAU / MAU ratio | 20% | 30%+ | Daily habit forming? |
| Stories read per session | 3+ | 5+ | Is content compelling? |
| Zones tapped per session | 2+ | 2.5+ | Is map UI working? |
| D1 retention | 40% | 50%+ | Do they come back? |
| D7 retention | 20% | 25%+ | Is it a habit? |
| Push notification open rate | 15%+ | 12%+ | Are alerts valued? |
| "Read Original" click rate | 10%+ | — | Are summaries sufficient or do they want more? |
| Zones followed per user | 3+ | 4+ | Personal investment |

### Kill Metrics (If These Fail, Pivot)
- D7 retention below 10% after 4 weeks → core loop isn't working
- Less than 1.5 zones tapped per session → map UI is failing
- More than 50% of users disable push notifications → alert strategy is wrong

---

## 7. What Comes After V1

### V1.5: The Social Layer (Month 3-4)
- User accounts with profiles
- Add friends / contacts sync
- Friends can "post" to a zone: share a link with a comment, or post an observation
- Friend posts appear as distinct pins/cards in zone feeds (visually different from news)
- Reactions on stories (🔥 👀 😡 💡)

### V2: Community & Identity (Month 5-8)
- Zone leaderboards ("Top contributors in Astoria")
- Verified local reporter badges
- Events layer on the map (concerts, markets, community board meetings)
- "Zone Chat" — lightweight group discussion per zone
- User-submitted tips and reports (citizen journalism lite)

### V3: Expansion & Monetization (Month 9-12)
- Launch city #2 (Chicago or LA)
- Local business profiles on map (organic, not ads initially)
- Sponsored zone stories (clearly labeled, from local businesses)
- Premium tier: ad-free, extra alerts, historical zone data
- Partnerships with local newsrooms (co-branded content)

---

## 8. Competitive Moat

Your long-term defensibility comes from three layers:

1. **Data moat** — Your geo-tagging pipeline and zone taxonomy become more accurate over time. The NYC gazetteer, source relationships, and summarization quality compound. Competitors starting later will have worse geo-tagging.

2. **Network moat (V1.5+)** — Once friends are posting on the map, switching costs rise. Your friend group's observations about your neighborhood aren't on any other platform.

3. **Identity moat (V2+)** — When "I'm an Astoria zone follower" becomes part of someone's identity, you've won. Zone-based community identity is something no national platform can replicate.

---

## 9. Naming & Positioning Candidates

| Name | Vibe | Domain Availability |
|------|------|---------------------|
| **ZoneNews** | Clear, functional, map-forward | Likely available |
| **Groundline** | Underground + local + newsfeed | Check availability |
| **Bloc** | Block-level news, short and memorable | Likely taken |
| **Mapletter** | Map + newsletter hybrid | Check availability |
| **Patch** (taken) | Already exists, but validates the concept | — |
| **Pinpoint** | Geographic precision, news at a point | Check availability |

**Tagline candidates:**
- "Your city, zoomed in."
- "News where you are."
- "The city is talking. Tap in."
- "Every block has a story."

---

*This is a living document. Update as you validate assumptions with real users.*
