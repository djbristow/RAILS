export function getReplacementCostChanges(original, updated) {
  const changes = {};
  for (const field of ["purchaseId", "rollingstockId", "repCost"]) {
    if (JSON.stringify(original[field]) !== JSON.stringify(updated[field])) {
      changes[field] = updated[field];
    }
  }
  for (const section of ["breakdown", "context", "modifications", "valuation"]) {
    for (const [field, value] of Object.entries(updated[section])) {
      if (JSON.stringify(original[section]?.[field]) !== JSON.stringify(value)) {
        changes[`${section}.${field}`] = value;
      }
    }
  }
  return changes;
}
