import { lazy, Suspense, useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowRight, ArrowUpRight, BadgeCheck, BarChart3, Bot, Check, ChevronDown, ClipboardCheck, Database, ExternalLink, Filter,
  FileCheck2, FileText, Flame, Gamepad2, Globe2, ImagePlus, MoreHorizontal, Play, RefreshCw, Search,
  ShieldAlert, Sparkles, TimerReset, TrendingUp, Workflow, X,
} from "lucide-react";
import { articles, games, workflowFixtures } from "./data/fixtures";
import { getLiveAutomation, unavailableLiveFeature } from "./adapters/api";
import type { LiveAutomation } from "./adapters/api";
import type { Article, HealthSnapshot, Mode } from "./types";
import { DemoBadge, PageHeading } from "./components/shell";

const ProductionChart = lazy(() => import("./components/ProductionChart").then((module) => ({ default: module.ProductionChart })));

function Select({ label, value, options, onChange }: { label: string; value: string; options: string[]; onChange: (value: string) => void }) {
  return <label className="select-field"><span className="sr-only">{label}</span><select aria-label={label} value={value} onChange={(event) => onChange(event.target.value)}>{options.map((option) => <option key={option}>{option}</option>)}</select><ChevronDown size={14} /></label>;
}

function PageTools({ mode, search, onSearch, game, onGame }: { mode: Mode; search?: string; onSearch?: (v: string) => void; game?: string; onGame?: (v: string) => void }) {
  return <div className="toolbar">{search !== undefined && <label className="search-box"><Search size={16} /><input aria-label="Search news" name="search" autoComplete="off" placeholder="Search stories…" value={search} onChange={(event) => onSearch?.(event.target.value)} /></label>}{game !== undefined && <Select label="Filter by game" value={game} options={["All games", ...games]} onChange={(v) => onGame?.(v)} />}{mode === "DEMO" && <DemoBadge />}</div>;
}

function StatusTag({ children }: { children: string }) {
  const tone = children.toLowerCase().replaceAll(" ", "-");
  return <span className={`status-tag ${tone}`}><i />{children}</span>;
}

function GameTag({ game }: { game: Article["game"] }) {
  const color = game === "Mobile Legends" ? "ml" : game === "Free Fire" ? "ff" : "pubg";
  return <span className={`game-tag ${color}`}><Gamepad2 size={12} />{game}</span>;
}

function Table({ rows, compact = false }: { rows: Article[]; compact?: boolean }) {
  return <div className="table-scroll"><table className={compact ? "compact-table" : ""}><thead><tr><th>STORY</th><th>GAME</th><th>SOURCE</th><th>STATUS</th><th>UPDATED</th><th><span className="sr-only">Open</span></th></tr></thead><tbody>{rows.map((article) => <tr key={article.id}>
    <td><Link className="story-link" to={`/articles/${article.id}`}>{article.title}</Link><small className="row-subtitle">{article.category} · {article.credibility} credibility</small></td>
    <td><GameTag game={article.game} /></td><td className="source-cell">{article.source}</td><td><StatusTag>{article.status}</StatusTag></td>
    <td className="time-cell">{new Intl.DateTimeFormat("en-ID", { hour: "2-digit", minute: "2-digit", day: "2-digit", month: "short", timeZone: "Asia/Jakarta" }).format(new Date(article.publishedAt))}</td>
    <td><Link className="row-open" aria-label={`Open ${article.title}`} to={`/articles/${article.id}`}><ArrowUpRight size={15} /></Link></td>
  </tr>)}</tbody></table>{rows.length === 0 && <div className="empty-state"><Search size={21} /><b>No matching stories</b><span>Try a different search or game filter.</span></div>}</div>;
}

function Metric({ label, value, change, Icon, tone }: { label: string; value: string; change: string; Icon: typeof TrendingUp; tone: string }) {
  return <article className="metric-card"><div className={`metric-icon ${tone}`}><Icon size={17} /></div><div className="metric-label">{label}</div><div className="metric-value">{value}</div><div className="metric-foot"><span className="metric-change"><ArrowUpRight size={13} />{change}</span><span>vs last 7 days</span></div></article>;
}

export function OverviewPage({ mode, health, checking, onRefresh }: { mode: Mode; health: HealthSnapshot | null; checking: boolean; onRefresh: () => void }) {
  const [game, setGame] = useState("All games");
  const [range, setRange] = useState("Last 7 days");
  const today = new Intl.DateTimeFormat("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric", timeZone: "Asia/Jakarta" }).format(new Date()).toUpperCase();
  const shown = useMemo(() => game === "All games" ? articles : articles.filter((row) => row.game === game), [game]);
  const metricRows: [string, string, string, typeof Search, string][] = mode === "DEMO" ? [
    ["Stories discovered", "247", "+18.6%", Search, "blue"], ["Topics in research", "18", "+6.2%", Flame, "violet"], ["Awaiting review", "08", "2 urgent", FileCheck2, "amber"], ["Approved this week", "21", "+12.4%", BadgeCheck, "green"],
  ] : [
    ["Backend liveness", health?.live === "connected" ? "Online" : "Unknown", "Read-only check", Globe2, "blue"], ["Database readiness", health?.ready === "connected" ? "Ready" : health?.ready === "error" ? "Unavailable" : "Unknown", "Read-only check", Database, "amber"], ["Automation API", "Unavailable", "Not implemented", Workflow, "violet"], ["Editorial metrics", "Unavailable", "No live API", FileText, "green"],
  ];
  return <>
    <PageHeading eyebrow={`${today} · ASIA/JAKARTA`} title="Good morning, Arif" description="Your newsroom at a glance. Here's what needs attention today." actions={<><Select label="Date range" value={range} options={["Last 7 days", "Last 30 days", "This quarter"]} onChange={setRange} /><button className="button secondary" onClick={onRefresh}><RefreshCw size={15} className={checking ? "spin" : ""} />Refresh</button></>} />
    {mode === "DEMO" && <div className="demo-banner"><Sparkles size={16} /><span><b>Demo workspace</b> — all article, activity and production figures on this screen are sample fixtures.</span><DemoBadge /></div>}
    {mode === "LIVE" && <div className={`connection-banner ${health?.live === "connected" ? "connected" : "disconnected"}`}><Globe2 size={16} /><span>{health?.message ?? "Checking local API health…"}</span><button className="text-button" onClick={onRefresh}>Check again <ArrowRight size={14} /></button></div>}
    <div className="section-row"><div><h2>Newsroom pulse</h2><p>Editorial activity across your workspace</p></div><Select label="Filter metrics by game" value={game} options={["All games", ...games]} onChange={setGame} /></div>
    <div className="metrics-grid">{metricRows.map(([label, value, change, Icon, tone]) => <Metric key={label} label={label} value={value} change={change} Icon={Icon} tone={tone} />)}</div>
    <div className="overview-grid">
      <section className="panel production-panel"><div className="panel-heading"><div><h2>Production activity</h2><p>Discovery signals and approved articles</p></div><span className="legend"><i className="legend-discovered" />Discovered <i className="legend-approved" />Approved</span></div>{mode === "DEMO" ? <div className="chart-wrap"><Suspense fallback={<div className="chart-loading">Loading chart…</div>}><ProductionChart /></Suspense></div> : <div className="empty-state chart-empty"><BarChart3 size={22} /><b>No live analytics endpoint</b><span>Switch to DEMO to preview the chart with clearly labeled sample data.</span></div>}</section>
      <section className="panel system-panel"><div className="panel-heading"><div><h2>System status</h2><p>Local service checks</p></div><span className="panel-live"><i />LOCAL</span></div><div className="system-list">
        <SystemRow Icon={TimerReset} label="Scheduler" value={mode === "DEMO" ? "Not running" : "Unavailable"} detail={mode === "DEMO" ? "Scheduler security gate blocked" : "No scheduler runtime configured"} />
        <SystemRow Icon={Bot} label="Workflow worker" value="Not running" detail="Native runner is not active" />
        <SystemRow Icon={Database} label="PostgreSQL" value={health?.ready === "connected" ? "Connected" : "Unprovisioned"} detail={health?.ready === "connected" ? "Project database ready" : "Project database is not available"} />
      </div><Link className="panel-link" to="/workflows">View system details <ArrowRight size={14} /></Link></section>
    </div>
    <div className="section-row section-row-tight"><div><h2>Editorial queue</h2><p>{mode === "DEMO" ? "Sample stories that need a newsroom decision" : "Live article data is not connected"}</p></div><Link className="text-link" to="/articles">View all articles <ArrowRight size={14} /></Link></div>
    {mode === "DEMO" ? <section className="panel queue-panel"><Table rows={shown.slice(0, 4)} compact /></section> : <div className="live-empty"><ShieldAlert size={18} /><span>{unavailableLiveFeature()}</span></div>}
    <div className="below-grid"><section className="panel"><div className="panel-heading"><div><h2>Workflow pipeline</h2><p>Configured workflow templates</p></div><Link to="/workflows" className="row-open" aria-label="Open workflows"><ArrowUpRight size={15} /></Link></div>{workflowFixtures.slice(0, 2).map((flow) => <div className="pipeline-row" key={flow.id}><span className="pipeline-icon"><Workflow size={16} /></span><div><b>{flow.name}</b><small>{flow.id} · {flow.lastRun}</small></div><StatusTag>{flow.state}</StatusTag></div>)}<Link to="/workflows" className="panel-link">Open workflows <ArrowRight size={14} /></Link></section>
      <section className="panel source-panel"><div className="panel-heading"><div><h2>Source health</h2><p>Approved source registry</p></div><Link to="/sources" className="text-link">View sources</Link></div>{["Moonton newsroom", "Garena community", "PUBG Mobile Esports"].map((name, index) => <div className="source-row" key={name}><span className="source-dot" /><span>{name}</span><small>{mode === "DEMO" ? ["Healthy", "Healthy", "Review needed"][index] : "Unavailable"}</small></div>)}</section></div>
  </>;
}

function SystemRow({ Icon, label, value, detail }: { Icon: typeof Database; label: string; value: string; detail: string }) {
  return <div className="system-row"><span className="system-icon"><Icon size={16} /></span><div className="system-copy"><b>{label}</b><small>{detail}</small></div><StatusTag>{value}</StatusTag></div>;
}

export function DiscoveryPage({ mode }: { mode: Mode }) {
  const [search, setSearch] = useState(""); const [game, setGame] = useState("All games"); const [category, setCategory] = useState("All categories"); const [sort, setSort] = useState("Newest first");
  const rows = useMemo(() => articles.filter((item) => (game === "All games" || item.game === game) && (category === "All categories" || item.category === category) && `${item.title} ${item.source} ${item.game}`.toLowerCase().includes(search.toLowerCase())).sort((a, b) => sort === "Newest first" ? b.publishedAt.localeCompare(a.publishedAt) : a.title.localeCompare(b.title)), [game, category, search, sort]);
  return <><PageHeading eyebrow="DISCOVERY / SIGNAL INBOX" title="News discovery" description="Scan source signals, compare credibility, and choose what deserves research." actions={<button className="button primary" disabled title="Source discovery is not implemented"><Sparkles size={15} />Find new signals</button>} />
    <div className="discovery-summary"><div><span className="summary-num">{mode === "DEMO" ? "24" : "—"}</span><span>new signals today</span></div><div><span className="summary-num">{mode === "DEMO" ? "06" : "—"}</span><span>high credibility</span></div><div><span className="summary-num">{mode === "DEMO" ? "03" : "—"}</span><span>possible duplicates</span></div><div className="summary-help"><Globe2 size={16} />{mode === "DEMO" ? "Sample source feed" : "Live source discovery is not connected"}</div></div>
    <div className="filter-bar"><PageTools mode={mode} search={search} onSearch={setSearch} game={game} onGame={setGame} /><Select label="Filter by category" value={category} options={["All categories", ...new Set(articles.map((row) => row.category))]} onChange={setCategory} /><Select label="Sort signals" value={sort} options={["Newest first", "Title A–Z"]} onChange={setSort} /></div>
    {mode === "LIVE" ? <LiveUnavailable /> : <section className="panel"><div className="panel-heading list-heading"><div><h2>Source signals <span className="count-pill">{rows.length}</span></h2><p>Credibility and source are shown before opening a story.</p></div><span className="freshness"><i />Updated moments ago</span></div><Table rows={rows} /></section>}
  </>;
}

export function ArticlesPage({ mode, detail = false }: { mode: Mode; detail?: boolean }) {
  const { id } = useParams(); const [search, setSearch] = useState(""); const [status, setStatus] = useState("All statuses"); const [game, setGame] = useState("All games");
  const item = articles.find((article) => article.id === id);
  if (detail && mode === "LIVE") return <><PageHeading eyebrow="CONTENT / ARTICLE" title="Article detail" description="Live article records are not connected." /><LiveUnavailable /></>;
  if (detail) return item ? <><PageHeading eyebrow={`CONTENT / ${item.game.toUpperCase()}`} title="Article workspace" description="Review source evidence and editorial status before drafting." actions={<Link className="button secondary" to="/articles"><ArrowRight size={15} />Back to articles</Link>} /><article className="panel article-detail"><div className="detail-meta"><GameTag game={item.game} /><StatusTag>{item.status}</StatusTag><span>{item.category}</span></div><h2>{item.title}</h2><p className="article-summary">{item.summary}</p><div className="detail-grid"><div><span>Source</span><b>{item.source}</b></div><div><span>Published</span><b>{new Intl.DateTimeFormat("en-ID", { dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Jakarta" }).format(new Date(item.publishedAt))}</b></div><div><span>Credibility</span><b>{item.credibility}</b></div><div><span>Evidence links</span><b>Not attached in fixture</b></div></div><div className="notice warning"><ShieldAlert size={17} />Demo content only. Source URLs and verified claims are intentionally not fabricated.</div><div className="article-actions"><button className="button secondary" disabled><FileText size={15} />Open editor</button><button className="button primary" disabled><ClipboardCheck size={15} />Send to review</button><small>Editorial write APIs are not available.</small></div></article></> : <><PageHeading eyebrow="CONTENT / LIBRARY" title="Article management" description="Track each story from research through editorial review." actions={<button className="button primary" disabled={mode === "LIVE"}><FileText size={15} />New article</button>} /><ArticlesList mode={mode} search={search} onSearch={setSearch} status={status} onStatus={setStatus} game={game} onGame={setGame} /></>;
  return <><PageHeading eyebrow="CONTENT / LIBRARY" title="Article management" description="Track each story from research through editorial review." actions={<button className="button primary" disabled={mode === "LIVE"}><FileText size={15} />New article</button>} /><ArticlesList mode={mode} search={search} onSearch={setSearch} status={status} onStatus={setStatus} game={game} onGame={setGame} /></>;
}

function ArticlesList({ mode, search, onSearch, status, onStatus, game, onGame }: { mode: Mode; search: string; onSearch: (v: string) => void; status: string; onStatus: (v: string) => void; game: string; onGame: (v: string) => void }) {
  const rows = articles.filter((item) => (status === "All statuses" || item.status === status) && (game === "All games" || item.game === game) && `${item.title} ${item.game}`.toLowerCase().includes(search.toLowerCase()));
  return <><div className="filter-bar"><PageTools mode={mode} search={search} onSearch={onSearch} game={game} onGame={onGame} /><Select label="Filter articles by status" value={status} options={["All statuses", ...new Set(articles.map((a) => a.status))]} onChange={onStatus} /></div>{mode === "LIVE" ? <LiveUnavailable /> : <section className="panel"><div className="panel-heading list-heading"><div><h2>All articles <span className="count-pill">{rows.length}</span></h2><p>Fixtures show the proposed editorial data shape.</p></div><button className="icon-button" aria-label="More article options" title="More actions are not connected" disabled><MoreHorizontal size={18} /></button></div><Table rows={rows} /></section>}</>;
}

export function VisualsPage({ mode }: { mode: Mode }) {
  const [ratio, setRatio] = useState("16:9"); const [template, setTemplate] = useState("Breaking update"); const [previewed, setPreviewed] = useState(false); const [articleId, setArticleId] = useState(articles[0].id); const selectedArticle = articles.find((item) => item.id === articleId) ?? articles[0];
  return <><PageHeading eyebrow="CREATIVE / VISUALS" title="Visual studio" description="Prepare an editorial image brief and inspect a layout preview." actions={<button className="button primary" disabled={mode === "LIVE"} onClick={() => setPreviewed(true)}><ImagePlus size={15} />Preview composition</button>} />
    {mode === "LIVE" ? <LiveUnavailable /> : <div className="visual-layout"><section className="panel visual-controls"><div className="panel-heading"><div><h2>Creative brief</h2><p>Local preview only · no image model connected</p></div><DemoBadge /></div><label className="form-field">Select article<select value={articleId} onChange={(event) => setArticleId(event.target.value)}>{articles.map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}</select></label><label className="form-field">Template<select value={template} onChange={(e) => setTemplate(e.target.value)}>{["Breaking update", "Patch notes", "Tournament result", "Event announcement"].map((v) => <option key={v}>{v}</option>)}</select></label><label className="form-field">Aspect ratio<select value={ratio} onChange={(e) => setRatio(e.target.value)}>{["16:9", "1:1", "4:5", "9:16"].map((v) => <option key={v}>{v}</option>)}</select></label><label className="form-field">Prompt preview<textarea readOnly value={`${template} editorial graphic for ${selectedArticle.game}. Use the approved newsroom palette; include no unlicensed character art or unverified claims.`} /></label><div className="notice info"><Sparkles size={16} />This preview is layout-only. No generated image is being created or saved.</div><button className="button secondary full-width" onClick={() => setPreviewed((v) => !v)}><RefreshCw size={15} />{previewed ? "Reset demo preview" : "Regenerate demo preview"}</button></section><section className="panel visual-preview"><div className="preview-head"><span>CANVAS PREVIEW</span><span>{ratio} · {previewed ? "Updated just now" : "Sample composition"}</span></div><div className={`art-canvas ratio-${ratio.replace(":", "-")}`}><div className="art-grid" /><span className="art-label">GAME UPDATE</span><h2>{template}<br /><i>worth a closer look.</i></h2><div className="art-foot"><span>GAMING NEWSROOM</span><span>{selectedArticle.game.toUpperCase()}</span></div><span className="art-orb orb-one" /><span className="art-orb orb-two" /></div><div className="preview-caption"><span><BadgeCheck size={15} />Typography and color only</span><span>Demo asset · not exportable</span></div></section></div>}
  </>;
}

export function EditorialPage({ mode }: { mode: Mode }) {
  const [note, setNote] = useState(""); const [items, setItems] = useState(articles.filter((a) => a.status === "Review"));
  return <><PageHeading eyebrow="QUALITY / REVIEW QUEUE" title="Editorial review" description="Verify claims, inspect source evidence, and record an editorial decision." actions={<span className="queue-counter"><span>{mode === "DEMO" ? items.length.toString().padStart(2, "0") : "—"}</span> awaiting your review</span>} />
    {mode === "LIVE" ? <LiveUnavailable /> : <div className="review-layout"><section className="review-list panel"><div className="panel-heading"><div><h2>Needs review</h2><p>Oldest first · 1 selected</p></div><button className="icon-button" aria-label="Filter review queue"><Filter size={16} /></button></div>{items.length ? items.map((item, i) => <button key={item.id} className={`review-item ${i === 0 ? "selected" : ""}`} onClick={() => undefined}><span className="review-item-game">{item.game === "Free Fire" ? "FF" : "ML"}</span><span className="review-item-copy"><b>{item.title}</b><small>{item.source} · 14 min ago</small></span><ChevronDown size={15} /></button>) : <div className="empty-state"><Check size={22} /><b>Review queue clear</b><span>There are no more sample stories.</span></div>}</section>
      {items[0] && <section className="panel review-detail"><div className="review-topline"><GameTag game={items[0].game} /><StatusTag>Needs review</StatusTag><span>Updated {new Intl.DateTimeFormat("en-ID", { timeStyle: "short", timeZone: "Asia/Jakarta" }).format(new Date(items[0].publishedAt))}</span></div><h2>{items[0].title}</h2><p className="article-summary">{items[0].summary}</p><div className="claim-box"><div><ShieldAlert size={16} /><b>Claim checks</b><span>2 claims need a primary source</span></div><ul><li><span className="claim-warn">Needs source</span> Event start date is not confirmed by a linked official notice.</li><li><span className="claim-pending">Verify wording</span> Reward availability varies by region.</li></ul></div><div className="evidence-block"><div><h3>Evidence sources</h3><small>No source URL is attached to this demo fixture.</small></div><button className="button ghost" disabled><ExternalLink size={14} />Open sources</button></div><label className="form-field">Reviewer note<textarea value={note} onChange={(e) => setNote(e.target.value)} placeholder="Add context for the next editor…" /></label><div className="review-actions"><button className="button secondary" onClick={() => setNote("Revision requested: attach primary source evidence for event dates.")}>Request revision</button><button className="button danger-outline" onClick={() => setItems((prev) => prev.slice(1))}><X size={15} />Reject</button><button className="button primary" onClick={() => setItems((prev) => prev.slice(1))}><Check size={15} />Approve demo item</button></div><p className="prototype-note">Decisions update only this local demo view; no editorial record is persisted.</p></section>}</div>}
  </>;
}

export function WorkflowsPage({ mode }: { mode: Mode }) {
  const [running, setRunning] = useState<string | null>(null);
  const [lastAction, setLastAction] = useState("");
  const [liveData, setLiveData] = useState<LiveAutomation | null>(null);
  const [liveError, setLiveError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    if (mode !== "LIVE") { setLiveData(null); setLiveError(null); return; }
    const controller = new AbortController();
    setLoading(true);
    setLiveError(null);
    getLiveAutomation(controller.signal)
      .then(setLiveData)
      .catch((error: unknown) => {
        if (!controller.signal.aborted) {
          setLiveData(null);
          setLiveError(error instanceof Error ? error.message : "Live automation could not be loaded.");
        }
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [mode, refreshKey]);

  const run = (id: string) => {
    if (mode === "DEMO") {
      setRunning(id);
      setLastAction(`${id} started in local demo mode.`);
      window.setTimeout(() => { setRunning(null); setLastAction(`${id} demo completed. No backend workflow was executed.`); }, 1000);
    }
  };

  return <>
    <PageHeading eyebrow="AUTOMATION / WORKFLOWS" title="AI workflows" description="Inspect registered workflows and their live execution readiness." />
    {mode === "DEMO" ? <>
      <div className="notice warning wide-notice"><ShieldAlert size={17} /><span><b>DEMO fixtures only.</b> Scheduler and worker status are not represented by sample values. APScheduler remains inactive and security-blocked.</span></div>
      <section className="panel workflow-list"><div className="panel-heading"><div><h2>Workflow registry</h2><p>Demo fixtures; no backend workflow was executed.</p></div></div>
        {workflowFixtures.map((flow) => <article className="workflow-row" key={flow.id}><span className="workflow-mark"><Workflow size={18} /></span><div className="workflow-info"><div><span className="workflow-id">{flow.id}</span><StatusTag>{flow.state}</StatusTag></div><h3>{flow.name}</h3><p>{flow.description}</p></div><button className="button secondary run-button" disabled={flow.state !== "Ready" || running !== null} onClick={() => run(flow.id)}><Play size={14} />{running === flow.id ? "Running?" : "Run demo"}</button></article>)}
      </section><p className="prototype-note" aria-live="polite">{lastAction}</p>
    </> : <section className="panel workflow-list" aria-live="polite">
      <div className="panel-heading"><div><h2>Live automation</h2><p>Read-only state reported by the PostgreSQL-backed API.</p></div><button className="button secondary" onClick={() => setRefreshKey((value) => value + 1)} disabled={loading}><RefreshCw size={15} />{loading ? "Refreshing?" : "Refresh"}</button></div>
      {loading && <p role="status">Loading live workflow state?</p>}
      {liveError && <div className="notice warning" role="alert">Live data unavailable: {liveError}</div>}
      {liveData && <>
        <div className="workflow-overview"><div className="workflow-stat"><span>WORKFLOWS</span><b>{liveData.workflows.items.length}</b><small>PostgreSQL registry</small></div><div className="workflow-stat"><span>SCHEDULER</span><b>{liveData.status.scheduler.some((item) => item.online) ? "Online" : "Offline"}</b><small>Based on recent heartbeat</small></div><div className="workflow-stat"><span>WORKERS</span><b>{liveData.status.workers.filter((item) => item.online).length} online</b><small>Heartbeat based</small></div><div className="workflow-stat"><span>RECENT RUNS</span><b>{liveData.runs.items.length}</b><small>Observed {new Intl.DateTimeFormat("en-ID", { timeStyle: "short", timeZone: "Asia/Jakarta" }).format(new Date(liveData.status.observed_at))} WIB</small></div></div>
        <h3>Workflow registry</h3>{liveData.workflows.items.length === 0 && <p>No workflows are registered.</p>}
        {liveData.workflows.items.map((flow) => <article className="workflow-row" key={flow.workflow_id}><span className="workflow-mark"><Workflow size={18} /></span><div className="workflow-info"><span className="workflow-id">{flow.workflow_id}</span><h3>{flow.name}</h3><p>{flow.description}</p></div><StatusTag>{flow.is_enabled ? "Enabled" : "Disabled"}</StatusTag><button className="button secondary run-button" disabled title="Mutation endpoints remain disabled until authentication exists">Run disabled</button></article>)}
        <h3>Execution history</h3>{liveData.runs.items.length === 0 ? <p>No live executions yet.</p> : liveData.runs.items.map((run) => <article className="workflow-row" key={run.id}><div className="workflow-info"><span className="workflow-id">{run.workflow_id} ? {run.id.slice(0, 8)}</span><StatusTag>{run.status}</StatusTag><p>{run.attempt_count}/{run.max_attempts} attempts ? {new Intl.DateTimeFormat("en-ID", { dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Jakarta" }).format(new Date(run.created_at))} WIB</p>{run.sanitized_error && <p role="alert">{run.sanitized_error}</p>}</div></article>)}
      </>}
    </section>}
  </>;
}

export function ModulePage({ title, eyebrow, description }: { title: string; eyebrow: string; description: string }) {
  return <><PageHeading eyebrow={eyebrow} title={title} description={description} /><section className="panel module-placeholder"><span className="module-icon"><Workflow size={20} /></span><h2>API contract not available</h2><p>This route is present for navigation and information architecture. It does not claim an unfinished production feature.</p><Link to="/dashboard" className="button secondary">Return to overview <ArrowRight size={15} /></Link></section></>;
}

function LiveUnavailable() {
  return <div className="live-empty"><Globe2 size={19} /><div><b>Live data unavailable</b><span>{unavailableLiveFeature()}</span></div></div>;
}
