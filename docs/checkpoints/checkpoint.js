"use strict";
const cells = JSON.parse(document.getElementById("physical-cells").textContent);
const budget = document.getElementById("budget");
const opening = document.getElementById("opening");
function showOpening() {
  for (const side of ["left", "right"]) {
    const cell = cells.find(row => row.deadline === Number(budget.value) &&
      row.opening === opening.value && row.guide === side + "-guide");
    const output = document.getElementById(side + "-out");
    output.textContent = cell.reachable ? "Reachable" : "Outside reach";
    output.classList.toggle("witness", cell.reachable);
  }
}
for (const input of [budget, opening]) input.addEventListener("change", showOpening);
showOpening();
document.getElementById("controls").hidden = false;
