const stages = [
  {
    "slug": "arrival",
    "title": "Arrival before the move",
    "description": "Both drives had just reached green. The robot was 0.75 m from its center.",
    "pair": [
      {
        "file": "arrival-shown.png",
        "metres": 0.75,
        "tick": 28,
        "action": "Arrived"
      },
      {
        "file": "arrival-shown.png",
        "metres": 0.75,
        "tick": 28,
        "action": "Arrived"
      }
    ]
  },
  {
    "slug": "move",
    "title": "First view after the move",
    "description": "The green goal moved 0.75 m while the robot stayed still. The robot was now 1.50 m from the center of green in each run.",
    "pair": [
      {
        "file": "move-shown.png",
        "metres": 1.5,
        "tick": 73,
        "action": "STOP"
      },
      {
        "file": "move-covered.png",
        "metres": 1.5,
        "tick": 73,
        "action": "FORWARD"
      }
    ]
  },
  {
    "slug": "hold",
    "title": "End of stationary hold",
    "description": "With the reminder shown, the robot stopped short. With it covered, the robot continued and held at green.",
    "pair": [
      {
        "file": "hold-shown.png",
        "metres": 1.5,
        "tick": 103,
        "action": "Held outside both goals"
      },
      {
        "file": "hold-covered.png",
        "metres": 0.75,
        "tick": 110,
        "action": "Held at green"
      }
    ]
  }
];

const chooser = document.querySelector(".chooser");
const select = document.querySelector("#stage");
chooser.hidden = false;
const previous = document.querySelector("#previous");
const next = document.querySelector("#next");
function step(offset) {
  select.selectedIndex = Math.max(0, Math.min(stages.length - 1, select.selectedIndex + offset));
  select.dispatchEvent(new Event("change"));
}
previous.addEventListener("click", () => step(-1));
next.addEventListener("click", () => step(1));
select.addEventListener("change", () => {
  const stage = stages[Number(select.value)];
  previous.disabled = select.selectedIndex === 0;
  next.disabled = select.selectedIndex === stages.length - 1;
  document.querySelector("#caption").textContent = stage.description;
  stage.pair.forEach((arm, index) => {
    const image = document.querySelector(`#image-${index}`);
    image.src = arm.file;
    const reminder = index === 0 ? "shown" : "covered";
    image.alt = `Native four-view mosaic with the orange reminder ${reminder}. ${stage.title}.`;
    document.querySelector(`#details-${index}`).textContent =
      `${arm.action} · ${arm.metres.toFixed(2)} m from green · tick ${arm.tick}`;
  });
});
