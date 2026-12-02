import Badge from "./ui/Badge.jsx";

export default function CostBadge({ status }) {
  const normalized = (status || "approx").toLowerCase();
  if (normalized === "verified") return <Badge variant="verified" size="sm">Verified</Badge>;
  if (normalized === "estimated") return <Badge variant="estimated" size="sm">Estimated</Badge>;
  // Treat "approx" and legacy "unknown" the same so the itinerary never
  // presents a bare "Unknown" to the user.
  return <Badge variant="estimated" size="sm">Approx</Badge>;
}
