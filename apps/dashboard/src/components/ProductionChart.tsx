import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { productionSeries } from "../data/fixtures";

export function ProductionChart() {
  return <ResponsiveContainer width="100%" height="100%"><LineChart data={productionSeries} margin={{ top: 12, right: 12, left: -20, bottom: 0 }}><CartesianGrid stroke="#243654" vertical={false} /><XAxis dataKey="day" stroke="#8291a5" tickLine={false} axisLine={false} tick={{ fontSize: 11 }} /><YAxis stroke="#8291a5" tickLine={false} axisLine={false} tick={{ fontSize: 11 }} /><Tooltip contentStyle={{ background: "#101d33", border: "1px solid #2b3c58", borderRadius: 10, color: "#e7eefb" }} /><Line type="monotone" dataKey="discovered" stroke="#38bdf8" strokeWidth={2.5} dot={false} isAnimationActive={false} /><Line type="monotone" dataKey="approved" stroke="#8b9cff" strokeWidth={2.5} dot={false} isAnimationActive={false} /></LineChart></ResponsiveContainer>;
}
