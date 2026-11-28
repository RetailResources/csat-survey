import { test } from "node:test";
import assert from "node:assert/strict";
import { filterRows, sortRows, formatDate } from "../public/lib.js";

const rows = [
  { region: "CENTRAL", district: "A", store: "One", score: 0 },
  { region: "CENTRAL", district: "B", store: "Two", score: 10 },
  { region: "WEST", district: "A", store: "Three", score: 5 },
  { region: "", district: "", store: "Four", score: null },
];

test("multi-select filters combine across fields and retain score zero", () => {
  assert.deepEqual(filterRows(rows, { region: ["CENTRAL"], district: ["A", "B"], store: [], score: ["0", "10"] }), rows.slice(0, 2));
  assert.deepEqual(filterRows(rows, { region: ["CENTRAL", "WEST"], district: ["A"], store: ["Three"], score: ["5"] }), [rows[2]]);
  assert.deepEqual(filterRows(rows, { region: [], score: [] }), rows);
  assert.deepEqual(filterRows(rows, { score: ["0"] }), [rows[0]]);
});

test("score sorting is numeric with blanks last in either direction", () => {
  assert.deepEqual(sortRows(rows, "score", 1).map((r) => r.score), [0, 5, 10, null]);
  assert.deepEqual(sortRows(rows, "score", -1).map((r) => r.score), [10, 5, 0, null]);
});

test("formats the report date and interaction timestamp", () => {
  assert.equal(formatDate("2026-11-26"), "11/26/2026");
  assert.equal(formatDate("2026-11-01 14:53:42"), "11/01/2026 14:53:42");
});
