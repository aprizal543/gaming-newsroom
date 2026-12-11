import type { Article, Game } from "../types";

export const games: Game[] = ["Mobile Legends", "Free Fire", "PUBG Mobile"];

export const articles: Article[] = [
  { id: "demo-ml-01", title: "Patch 2.1.18 adjusts ranked matchmaking and emblem balance", game: "Mobile Legends", category: "Patch notes", source: "Moonton newsroom", publishedAt: "2026-12-11T08:20:00+07:00", status: "Researching", credibility: "High", summary: "A developer update outlines a matchmaking adjustment and a small set of emblem balance changes. This fixture exists only to demonstrate review controls." },
  { id: "demo-ff-02", title: "Winterlands returns with a new squad survival event", game: "Free Fire", category: "Event", source: "Garena community", publishedAt: "2026-12-11T07:45:00+07:00", status: "Review", credibility: "High", summary: "The seasonal event page describes a limited-time squad mode and reward track. Confirm dates against the official in-game notice before publication." },
  { id: "demo-pubg-03", title: "PUBG Mobile esports calendar adds regional qualifiers", game: "PUBG Mobile", category: "Esports", source: "PUBG Mobile Esports", publishedAt: "2026-12-10T21:10:00+07:00", status: "Draft", credibility: "High", summary: "A sample schedule update groups regional qualifiers by week. This is sample newsroom content and has not been independently verified." },
  { id: "demo-ml-04", title: "New collaboration teaser appears in the official channel", game: "Mobile Legends", category: "Announcement", source: "Official social channel", publishedAt: "2026-12-10T18:30:00+07:00", status: "New", credibility: "Medium", summary: "A teaser suggests a future collaboration but gives no confirmed launch date. Keep claims limited until a primary source confirms details." },
  { id: "demo-ff-05", title: "Booyah Pass season preview: rewards and dates to verify", game: "Free Fire", category: "Guide", source: "Garena newsroom", publishedAt: "2026-12-10T15:00:00+07:00", status: "Scheduled", credibility: "High", summary: "Example source notes for a seasonal preview. Exact dates and reward names require source verification." },
];

export const productionSeries = [
  { day: "Mon", discovered: 32, approved: 4 },
  { day: "Tue", discovered: 27, approved: 3 },
  { day: "Wed", discovered: 41, approved: 5 },
  { day: "Thu", discovered: 35, approved: 2 },
  { day: "Fri", discovered: 48, approved: 4 },
  { day: "Sat", discovered: 29, approved: 3 },
  { day: "Sun", discovered: 37, approved: 4 },
];

export const workflowFixtures = [
  { id: "WF-00", name: "System health check", description: "Check backend liveness and readiness", state: "Ready", lastRun: "Today, 09:42", duration: "1.8s" },
  { id: "WF-01", name: "News discovery", description: "Collect from approved game sources", state: "Draft", lastRun: "Not run", duration: "—" },
  { id: "WF-02", name: "Research & verification", description: "Build evidence for selected topics", state: "Draft", lastRun: "Not run", duration: "—" },
];
