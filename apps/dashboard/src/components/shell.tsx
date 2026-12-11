import * as Dialog from "@radix-ui/react-dialog";
import { useState } from "react";
import {
  Activity, BarChart3, Bell, BookOpen, CalendarDays, ChevronDown, ChevronLeft, ChevronRight,
  ClipboardCheck, Command, Compass, FileImage, FileText, Flame, LayoutDashboard,
  ListChecks, Menu, Radio, Settings2, ShieldCheck, Sparkles, X,
} from "lucide-react";
import { Link, NavLink } from "react-router-dom";
import type { HealthSnapshot, Mode } from "../types";
import type { ReactNode } from "react";

const groups = [
  { label: "WORKSPACE", links: [
    { to: "/dashboard", label: "Overview", Icon: LayoutDashboard },
    { to: "/discovery", label: "News discovery", Icon: Compass, count: "24" },
    { to: "/topics", label: "Topic intelligence", Icon: Flame },
  ] },
  { label: "PRODUCTION", links: [
    { to: "/articles", label: "Articles", Icon: FileText, count: "08" },
    { to: "/visuals", label: "Visual studio", Icon: FileImage },
    { to: "/editorial", label: "Editorial review", Icon: ClipboardCheck, count: "03" },
    { to: "/calendar", label: "Calendar", Icon: CalendarDays },
  ] },
  { label: "SYSTEM", links: [
    { to: "/workflows", label: "AI workflows", Icon: ListChecks },
    { to: "/sources", label: "Sources", Icon: Radio },
    { to: "/analytics", label: "Analytics", Icon: BarChart3 },
    { to: "/usage", label: "Usage & cost", Icon: Activity },
    { to: "/logs", label: "Activity log", Icon: BookOpen },
  ] },
];

type Props = { children: ReactNode; mode: Mode; onModeChange: (mode: Mode) => void; health: HealthSnapshot | null; checking: boolean; onRefresh: () => void; pathname: string };

function NavContent({ collapsed, onNavigate }: { collapsed?: boolean; onNavigate?: () => void }) {
  return <>
    <Link className="brand-lockup" to="/dashboard" onClick={onNavigate} aria-label="Gaming Newsroom home">
      <span className="brand-mark"><Command size={19} strokeWidth={2.5} /></span>
      {!collapsed && <span className="brand-name">newsroom<span>.</span><small>GAMING INTELLIGENCE</small></span>}
    </Link>
    {groups.map((group) => <div className="nav-group" key={group.label}>
      {!collapsed && <div className="nav-group-label">{group.label}</div>}
      {group.links.map(({ to, label, Icon, count }) => <NavLink key={to} to={to} onClick={onNavigate} className={({ isActive }) => `nav-link${isActive ? " active" : ""}`} title={collapsed ? label : undefined}>
        <Icon size={17} strokeWidth={1.8} /><span>{label}</span>{count && !collapsed ? <small>{count}</small> : null}
      </NavLink>)}
    </div>)}
    {!collapsed && <div className="sidebar-bottom">
      <NavLink to="/settings" className="nav-link"><Settings2 size={17} /><span>Settings</span></NavLink>
      <div className="plan-card"><div className="plan-icon"><Sparkles size={15} /></div><div><b>Editorial workspace</b><small>3 games · Demo environment</small></div><ChevronRight size={15} /></div>
      <div className="profile-row"><span className="avatar">AN</span><div className="profile-copy"><b>Arif Nugraha</b><small>Managing editor</small></div><ChevronDown size={15} /></div>
    </div>}
  </>;
}

function HealthPill({ health, checking }: { health: HealthSnapshot | null; checking: boolean }) {
  const text = checking ? "Checking API" : !health ? "API not checked" : health.live === "connected" && health.ready === "connected" ? "API ready" : health.live === "connected" ? "API live · DB unavailable" : "API offline";
  const state = checking ? "pending" : !health ? "unknown" : health.live === "connected" && health.ready === "connected" ? "healthy" : "warning";
  return <span className={`health-pill ${state}`}><i />{text}</span>;
}

export function DashboardShell({ children, mode, onModeChange, health, checking, onRefresh, pathname }: Props) {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const title = pathname.split("/").filter(Boolean).at(-1)?.replaceAll("-", " ") ?? "dashboard";
  const titleCase = title.replace(/\b\w/g, (c) => c.toUpperCase());
  return <div className="app-shell">
    <aside className={`sidebar desktop-sidebar${collapsed ? " collapsed" : ""}`}><nav className="sidebar-nav" aria-label="Main navigation"><NavContent collapsed={collapsed} /></nav></aside>
    <div className="workspace">
      <header className="topbar">
        <div className="topbar-left">
          <Dialog.Root open={mobileOpen} onOpenChange={setMobileOpen}>
            <Dialog.Trigger asChild><button className="icon-button mobile-menu" aria-label="Open navigation"><Menu size={19} /></button></Dialog.Trigger>
            <Dialog.Portal><Dialog.Overlay className="drawer-overlay" /><Dialog.Content className="mobile-drawer"><div className="drawer-head"><div><Dialog.Title>Navigation</Dialog.Title><Dialog.Description className="sr-only">Choose a destination in the newsroom workspace.</Dialog.Description></div><Dialog.Close asChild><button className="icon-button" aria-label="Close navigation"><X size={18} /></button></Dialog.Close></div><nav className="sidebar-nav" aria-label="Main navigation"><NavContent onNavigate={() => setMobileOpen(false)} /></nav></Dialog.Content></Dialog.Portal>
          </Dialog.Root>
          <button className="icon-button collapse-button" aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"} title={collapsed ? "Expand sidebar" : "Collapse sidebar"} onClick={() => setCollapsed((value) => !value)}><ChevronLeft size={17} /></button>
          <div className="breadcrumb"><span>Workspace</span><ChevronRight size={13} /><b>{titleCase}</b></div>
        </div>
        <div className="topbar-actions">
          <HealthPill health={health} checking={checking} />
          <label className="mode-switch"><span className={mode === "DEMO" ? "selected" : ""}>DEMO</span><input aria-label="Use live API mode" type="checkbox" checked={mode === "LIVE"} onChange={(event) => onModeChange(event.target.checked ? "LIVE" : "DEMO")} /><span className={mode === "LIVE" ? "selected" : ""}>LIVE</span></label>
          <button className="icon-button refresh-button" aria-label="Refresh backend health" title="Refresh backend health" onClick={onRefresh}><Activity size={17} /></button>
          <button className="icon-button notification-button" aria-label="Notifications unavailable" title="Notifications are not connected" disabled><Bell size={17} /><i /></button>
          <span className="top-avatar">AN</span>
        </div>
      </header>
      <main className="main-content" id="main-content"><a className="skip-link" href="#main-content">Skip to content</a>{children}</main>
      <footer className="app-footer"><span>AI GAMING NEWSROOM <b>V2</b></span><span><ShieldCheck size={13} /> Local workspace · Asia/Jakarta</span></footer>
    </div>
  </div>;
}

export function PageHeading({ eyebrow, title, description, actions }: { eyebrow: string; title: string; description: string; actions?: ReactNode }) {
  return <div className="page-heading"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>{actions && <div className="page-actions">{actions}</div>}</div>;
}

export function DemoBadge() { return <span className="demo-badge"><span /> DEMO DATA</span>; }
