export type Game = "Mobile Legends" | "Free Fire" | "PUBG Mobile";
export type Mode = "DEMO" | "LIVE";

export type Article = {
  id: string;
  title: string;
  game: Game;
  category: string;
  source: string;
  publishedAt: string;
  status: "New" | "Researching" | "Review" | "Draft" | "Scheduled";
  credibility: "High" | "Medium";
  summary: string;
};

export type HealthSnapshot = {
  live: "connected" | "error";
  ready: "connected" | "error" | "unknown";
  message: string;
};
