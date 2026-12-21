const events = [
  { at: "09:12", text: "Attempt 1 started" },
  { at: "09:40", text: "Attempt 1 blocked: review requested changes" },
  { at: "10:05", text: "Attempt 2 started" },
];

document.getElementById("copy-revision").addEventListener("click", () => {
  navigator.clipboard.writeText(document.getElementById("revision").textContent);
});

const list = document.getElementById("events");
for (const entry of events) {
  const item = document.createElement("li");
  item.textContent = `${entry.at} ${entry.text}`;
  list.append(item);
}

const toggle = document.getElementById("show-history");
const panel = document.getElementById("history");
toggle.addEventListener("click", () => {
  const open = panel.hidden;
  panel.hidden = !open;
  toggle.setAttribute("aria-expanded", String(open));
});
