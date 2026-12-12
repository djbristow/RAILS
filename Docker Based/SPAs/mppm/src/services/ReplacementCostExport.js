const objectId = (value) => typeof value === "string" ? value : value?.$oid ?? "";

function flattenFields(value, path, result) {
  if (value !== null && typeof value === "object") {
    const keys = Object.keys(value);
    if (keys.length === 1 && keys[0] === "$date") {
      const date = value.$date;
      const dateValue = typeof date === "object" && date !== null && "$numberLong" in date
        ? new Date(Number(date.$numberLong)).toISOString()
        : date;
      return flattenFields(dateValue, path, result);
    } else if (keys.length === 1 && ["$oid", "$numberDouble", "$numberInt", "$numberLong", "$numberDecimal"].includes(keys[0])) {
      return flattenFields(value[keys[0]], path, result);
    } else if (keys.length) {
      for (const key of keys) {
        flattenFields(value[key], path ? `${path}.${key}` : key, result);
      }
      return;
    } else {
      value = "";
    }
  }
  if (Object.hasOwn(result, path)) {
    throw new Error(`Duplicate export column: ${path}`);
  }
  result[path] = value ?? "";
}

export function prepareReplacementCostExport(costs, purchases) {
  const purchaseNumbers = new Map(purchases.map((purchase) => [objectId(purchase._id), purchase.num]));
  let unmatchedPurchases = 0;
  const data = costs.map((cost) => {
    const purchaseId = objectId(cost.purchaseId);
    if (purchaseId && !purchaseNumbers.has(purchaseId)) unmatchedPurchases++;
    const record = {
      ...cost,
      _id: objectId(cost._id),
      purchaseId,
      rollingstockId: objectId(cost.rollingstockId),
      purchaseNumber: purchaseNumbers.get(purchaseId) ?? "",
      roadName: cost.context?.roadName ?? "",
      roadNumber: cost.context?.roadNumber ?? "",
    };
    const row = {};
    flattenFields(record, "", row);
    return row;
  });
  return { data, unmatchedPurchases };
}
