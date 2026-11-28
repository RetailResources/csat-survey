export function filterRows(rows, filters) {
  return rows.filter((row) => Object.entries(filters).every(([key, values]) =>
    values.length === 0 || values.includes(String(row[key] ?? ""))));
}

export function sortRows(rows, key, direction) {
  return [...rows].sort((a, b) => {
    const left = a[key], right = b[key];
    if (left === null || left === "") return right === null || right === "" ? 0 : 1;
    if (right === null || right === "") return -1;
    const result = key === "score" ? left - right : String(left).localeCompare(String(right), undefined, { numeric: true });
    return result * direction;
  });
}

export function formatDate(value) {
  const match = /^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}:\d{2}(?::\d{2})?))?$/.exec(value);
  return match ? `${match[2]}/${match[3]}/${match[1]}${match[4] ? ` ${match[4]}` : ""}` : value;
}
