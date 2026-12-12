import moment from "moment";

export function formatReplacementCostDate(value) {
  if (value == null || value === "") return "";

  if (typeof value === "object" && !(value instanceof Date)) {
    if (!Object.hasOwn(value, "$date")) return "Invalid date";
    value = value.$date;
    if (value && typeof value === "object" && Object.hasOwn(value, "$numberLong")) {
      const milliseconds = value.$numberLong;
      if (typeof milliseconds !== "string" || !/^-?\d+$/.test(milliseconds)) return "Invalid date";
      value = Number(milliseconds);
      if (!Number.isSafeInteger(value)) return "Invalid date";
    }
  }

  let date;
  if (typeof value === "string") {
    date = moment.utc(value, moment.ISO_8601, true);
  } else if (typeof value === "number" || value instanceof Date) {
    date = moment.utc(value);
  } else {
    return "Invalid date";
  }
  return date.isValid() ? date.format("YYYY-MM-DD") : "Invalid date";
}
