// Frontend-only fallback approximations for itinerary cost fields the
// backend reports as "unknown". The backend intentionally keeps unknown
// categories blank so verified/estimated flags stay honest; this module
// paints the display layer with typical tourist costs for Agra-region
// heritage visits so every line has a number.
//
// Numbers are pitched to match widely published tourist tariffs and
// travel-blog ranges for Agra heritage sites (e.g. Agra tourism pages,
// IATO guide rate cards, common auto-rickshaw fare ranges). They are
// NOT verified for the individual stop; the display wraps them in
// "~ ₹X" so they remain visibly approximate.

const FREE_ENTRY_KEYWORDS = [
  "delhi gate",
  "roman catholic cemetery",
  "cemetery",
  "mankameshwar",
  "jama masjid",
  "guru ka taal",
  "soami bagh",
  "ram bagh",
  "aram bagh",
  "mehtab bagh",
  "balkeshwar",
  "chini ka rauza",
];

const PAID_ENTRY_KEYWORDS = [
  ["taj mahal", 50],
  ["agra fort", 50],
  ["fatehpur sikri", 50],
  ["akbar", 50],
  ["akbar's tomb", 50],
  ["sikandra", 50],
  ["itimad", 30],
  ["itimad-ud-daulah", 30],
  ["tomb of mariam", 25],
  ["mariam", 25],
  ["keoladeo", 75],
];

function approxEntry(placeName = "") {
  const n = placeName.toLowerCase();
  for (const [key, amount] of PAID_ENTRY_KEYWORDS) {
    if (n.includes(key)) return amount;
  }
  if (FREE_ENTRY_KEYWORDS.some((k) => n.includes(k))) return 0;
  // Fallback for any unlisted Agra-area heritage stop.
  return 25;
}

function approxTransport(placeName = "") {
  const n = placeName.toLowerCase();
  // Short local hop inside Agra by auto-rickshaw.
  if (n.includes("fatehpur sikri")) return 650; // Agra ↔ Fatehpur Sikri taxi/shared.
  if (n.includes("akbar") || n.includes("sikandra")) return 200;
  if (n.includes("keoladeo") || n.includes("bharatpur")) return 1200;
  return 80;
}

function approxFood(placeName = "") {
  const n = placeName.toLowerCase();
  if (n.includes("lunch") || n.includes("meal") || n.includes("dinner")) return 350;
  // Typical per-stop light meal / snack near Agra heritage sites.
  return 200;
}

function approxGuide() {
  // Unofficial on-site guide; licensed half-day is already known at ₹2,050.
  return 500;
}

function approxParking(vehicleType) {
  switch ((vehicleType || "").toLowerCase()) {
    case "two_wheeler":
      return 30;
    case "tempo_traveller":
      return 150;
    case "bus":
      return 300;
    case "car_taxi":
    default:
      return 100;
  }
}

export function resolveCost({
  label,
  value,
  status,
  placeName,
  parkingVehicleType,
}) {
  // Backend had a value — keep its number and status.
  if (status !== "unknown" && value != null) {
    return { value, status, isApprox: false };
  }
  let approx;
  switch (label) {
    case "Entry":
      approx = approxEntry(placeName);
      break;
    case "Transport":
      approx = approxTransport(placeName);
      break;
    case "Food":
      approx = approxFood(placeName);
      break;
    case "Guide":
      approx = approxGuide();
      break;
    case "Parking":
      approx = approxParking(parkingVehicleType);
      break;
    default:
      approx = 0;
  }
  return { value: approx, status: "approx", isApprox: true };
}
