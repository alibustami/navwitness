"use strict";

const rows = (() => {
  const [header, ...lines] = document
    .getElementById("measured-rows")
    .textContent.trim()
    .split("\n");
  const keys = header.split(",");
  return lines.map((line) =>
    Object.fromEntries(line.split(",").map((v, i) => [keys[i], v])),
  );
})();
const get = (id) => document.getElementById(id);
const ranges = {
  below_2: "below 2 m",
  "2_to_2.5": "2 to under 2.5 m",
  "2.5_to_3": "2.5 to under 3 m",
  "3_to_3.25": "3 to under 3.25 m",
  "3.25_or_more": "at least 3.25 m",
};
const outcomes = {
  win: ["+", "Different route only"],
  lose: ["−", "Same route only"],
  both: ["=", "Both stopped inside"],
  neither: ["·", "Neither stopped inside"],
  missing: ["?", "Unresolved"],
};
const directions = { 1: "Route 1 → 2", 2: "Route 2 → 1" };
const id = (r) => [r.building, r.direction, r.human_version].join("-");
const radiusInputs = [...document.querySelectorAll("#radius input")];
let selected = "A-1-1";
const activeRadius = () => radiusInputs.find((input) => input.checked).value;
const signed = (n) => (n < 0 ? "−" + Math.abs(n) : n > 0 ? "+" + n : "0");

function outcome(r) {
  if (r.opening_match === "0") return "missing";
  return ["neither", "win", "lose", "both"][
    2 * Number(r.first_success) + Number(r.second_success)
  ];
}

function summarize(group) {
  const counts = { win: 0, lose: 0, both: 0, neither: 0, missing: 0 };
  for (const row of group) counts[outcome(row)]++;
  const net = counts.win - counts.lose;
  return {
    ...counts,
    enrolled: group.length,
    matched: group.length - counts.missing,
    low: net - counts.missing,
    high: net + counts.missing,
  };
}

function textEl(tag, message) {
  const item = document.createElement(tag);
  item.textContent = message;
  return item;
}

function inspect(primary) {
  const pair = primary.find((r) => id(r) === selected);
  get("pair-heading").textContent = "Building " + pair.building;
  get("pair-sub").textContent =
    directions[pair.direction] + " · Human guide " + pair.human_version;
  const arms = [
    ["first", "New words, same route"],
    ["second", "New words, different route"],
  ];
  get("arms").replaceChildren(
    ...arms.map(([prefix, label]) => {
      const entry = document.createElement("div");
      const ended =
        pair[prefix + "_end"] === "stop" ? "Voluntary STOP" : "Decision limit";
      entry.append(
        textEl("dt", label),
        textEl(
          "dd",
          ended +
            " · " +
            ranges[pair[prefix + "_range_m"]] +
            " from the alternative destination.",
        ),
      );
      return entry;
    }),
  );
  const name = outcome(pair);
  get("grade").textContent =
    name === "missing"
      ? "Initial RGB images differed. Both endpoints are observable. This pair’s contribution to the comparison is unknown."
      : outcomes[name][1] +
        ". The opening observations and first action matched.";
  for (const btn of get("matrix-body").querySelectorAll("button")) {
    btn.setAttribute("aria-pressed", String(btn.dataset.pair === selected));
    btn.tabIndex = btn.dataset.pair === selected ? 0 : -1;
  }
}

function makeMatrix(primary) {
  const body = [];
  for (const house of "ABCDEFG") {
    const tr = document.createElement("tr");
    const label = textEl("th", house);
    label.scope = "row";
    tr.append(label);
    for (const direction of ["1", "2"])
      for (const version of ["1", "2"]) {
        const pair = primary.find(
          (r) =>
            r.building === house &&
            r.direction === direction &&
            r.human_version === version,
        );
        const grade = outcome(pair),
          [mark, description] = outcomes[grade];
        const btn = document.createElement("button");
        btn.type = "button";
        btn.dataset.pair = id(pair);
        const glyph = textEl("span", mark);
        glyph.className = "outcome " + grade;
        glyph.setAttribute("aria-hidden", "true");
        btn.append(glyph);
        btn.setAttribute(
          "aria-label",
          `Building ${house}, ${directions[direction]}, guide ${version}, ${description}`,
        );
        btn.addEventListener("click", () => {
          selected = id(pair);
          inspect(primary);
        });
        btn.addEventListener("keydown", (event) => {
          const offsets = {
            ArrowRight: 1,
            ArrowLeft: -1,
            ArrowDown: 4,
            ArrowUp: -4,
          };
          if (!(event.key in offsets)) return;
          event.preventDefault();
          const buttons = [...get("matrix-body").querySelectorAll("button")];
          const next = buttons.indexOf(btn) + offsets[event.key];
          if (next >= 0 && next < buttons.length) {
            buttons[next].click();
            buttons[next].focus();
          }
        });
        const td = document.createElement("td");
        td.append(btn);
        tr.append(td);
      }
    body.push(tr);
  }
  get("matrix-body").replaceChildren(...body);
  inspect(primary);
}

function controls(filtered) {
  const designs = [
    ["canonical_destinations", "0", "Canonical destination change"],
    ["same_destination", "1", "Same route, guide 1"],
    ["same_destination", "2", "Same route, guide 2"],
  ];
  get("controls-body").replaceChildren(
    ...designs.map(([kind, version, title]) => {
      const s = summarize(
        filtered.filter(
          (r) => r.contrast === kind && r.human_version === version,
        ),
      );
      const row = document.createElement("tr"),
        name = textEl("th", title);
      name.scope = "row";
      row.append(
        name,
        textEl("td", s.matched + " / " + s.enrolled),
        textEl("td", s.win + " / " + s.lose),
        textEl("td", signed(s.low) + " to " + signed(s.high)),
      );
      return row;
    }),
  );
  const same = filtered.filter((r) => r.contrast === "same_destination");
  const unchanged = same.filter(
    (r) => r.human_version === "1" && r.first_success === "1",
  ).length;
  const newGuides = same.filter((r) => r.second_success === "1").length;
  get("factual").textContent =
    `At this radius, the unchanged guide stopped successfully at its own goal in ${unchanged}/14 drives. Same-route rewordings did so in ${newGuides}/28 drives. The baseline appears in both version comparisons.`;
}

function render() {
  const radius = activeRadius(),
    metres = Number(radius) / 100;
  const filtered = rows.filter((r) => r.radius_cm === radius);
  const primary = filtered.filter(
    (r) => r.contrast === "different_destination",
  );
  const s = summarize(primary);
  get("summary").textContent =
    `At ${metres} m, the different-route drive alone stopped at the alternative destination in ${s.win} of ${s.matched} matched pairs. The same-route drive alone did so in ${s.lose}. Neither succeeded in ${s.neither}.`;
  get("bounds").textContent =
    `The initial RGB images differed in ${s.missing} comparisons. Across all ${s.enrolled} assignments, the net difference in successful STOPs ranges from ${signed(s.low)} to ${signed(s.high)}. These bounds allow each unresolved pair to gain or lose a STOP.`;
  get("control-caption").textContent =
    `Ordinary controls at a ${metres} m STOP radius. Gains and losses count matched pairs. Net bounds include all assigned pairs.`;
  makeMatrix(primary);
  controls(filtered);
}
for (const input of radiusInputs) input.addEventListener("change", render);
render();
