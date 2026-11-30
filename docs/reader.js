const byId = (id) => document.getElementById(id);

function updateReference({ blocks, cameras }) {
  const placement = Number(byId("rd-placement").value);
  const view = byId("rd-view").value;
  const rule = byId("rd-rule").value;
  const block = blocks.find(
    (row) => row.placement === placement && row.mode === "sync",
  );
  const reading = block.control_composition[rule];
  const [historical, current] = ["historical", "current"].map(
    (word) => reading.wrong_STOP_by_arm[`${view}-${word}`],
  );
  const pictures = cameras[placement - 1];
  byId("first").src = view === "reverse" ? pictures.earlier : pictures.later;
  byId("current").src = pictures.later;
  byId("rd-score").textContent =
    `${reading.rd_pp > 0 ? "+" : ""}${reading.rd_pp} pp`;
  byId("rd-observed").textContent =
    `Wrong-chair STOPs at placement ${placement}, ${view === "reverse" ? "after reversal" : "stationary view"}: ${100 * historical}% for earlier wording and ${100 * current}% for current wording. Both clocks gave the same control contrast.`;
}

function updateReminder(rows) {
  const history = byId("cgr-history").value;
  const cue = byId("cgr-cue").value;
  const match = rows.find(
    (r) => r.map === 0 && r.history === history && r.arm === cue,
  );
  const visible = cue === "reveal";
  byId("cue-image").src = visible
    ? "media/source-present.png"
    : "media/source-covered.png";
  byId("cue-image").alt = visible
    ? "The old orange post is exposed at the matched cue."
    : "The old orange post is covered at the same cue.";
  byId("cgr-observed").textContent =
    `Earlier pursuit: ${history === "A" ? "orange" : "blue"}. With orange ${visible ? "present" : "covered"}, the specialist stopped at green and held for ${match.stable_stop_samples} samples. No return to orange.`;
}

function updateOptions(rows) {
  const placement = Number(byId("pol-placement").value);
  const clock = byId("pol-clock").value;
  const pair = rows
    .filter((r) => r.placement === placement && r.clock === clock)
    .sort((a, b) => a.future_goal - b.future_goal);
  byId("pol-table").replaceChildren(
    ...pair.map((item) => {
      const row = document.createElement("tr");
      const fields = [
        `Goal ${item.future_goal + 1}`,
        item.eligible_for_execution ? "Yes" : "No",
        !item.physical_drive_observed
          ? "Unrun"
          : item.clean_stop
            ? "Correct"
            : "Outside radius",
      ];
      for (const [i, value] of fields.entries()) {
        const cell = document.createElement(i === 0 ? "th" : "td");
        if (i === 0) cell.scope = "row";
        cell.textContent = value;
        row.append(cell);
      }
      return row;
    }),
  );
  const possible = pair.filter((r) => r.eligible_for_execution).length;
  byId("pol-readout").textContent =
    `At placement ${placement}, the assigned ${pair[0].prescribed_turn} turn left ${possible} of 2 equally likely goals reachable. The forward opening retained both.`;
}

async function start() {
  const response = await fetch("measurements.json");
  if (!response.ok) throw Error("Measurements unavailable");
  const data = await response.json();
  for (const [ids, render, rows] of [
    [["rd-placement", "rd-view", "rd-rule"], updateReference, data.reference],
    [["cgr-history", "cgr-cue"], updateReminder, data.cancellation],
    [["pol-placement", "pol-clock"], updateOptions, data.option],
  ]) {
    for (const id of ids)
      byId(id).addEventListener("change", () => render(rows));
    render(rows);
  }
}
start().catch(() => {
  byId("load-error").hidden = false;
});
