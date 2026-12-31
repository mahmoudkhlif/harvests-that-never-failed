const $ = id => document.getElementById(id), NS = "http://www.w3.org/2000/svg";
function add(parent, tag, attrs = {}, text) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (text !== undefined) e.textContent = text;
  return parent.appendChild(e);
}
const INK = "#1d2a33", RED = "#c8323c", GREY = "#a9b4bd", SOFT = "#5d6b75", LINE = "#d5dbdf";

// ---- map ----
const data = {};
for (const line of COUNTRIES.split("\n")) {
  const [iso, s, fr, nr, fg, ng, sil, ppl] = line.split(" ");
  data[iso] = { s, fr: +fr, nr: +nr, fg: +fg, ng: +ng, sil: +sil / 10, ppl: ppl === "-" ? null : +ppl / 10 };
}
const REPORTED = [63, 65, 67, 70, 70, 69, 68, 69, 67, 68, 64, 62, 62, 63, 64, 64, 64, 64, 62, 68, 66, 62];
const map = $("map"), paths = {};
let only = false, year = 21, chosen = null, timer = null;
const defs = add(map, "defs"), pat = add(defs, "pattern", { id: "none", width: 5, height: 5, patternUnits: "userSpaceOnUse" });
add(pat, "rect", { width: 5, height: 5, fill: "#fff" }); add(pat, "circle", { cx: 1.5, cy: 1.5, r: .7, fill: GREY });
for (const iso in MAP) {
  const p = add(map, "path", { d: MAP[iso][1] });
  add(p, "title", {}, MAP[iso][0]);
  p.onclick = () => { chosen = chosen === iso ? null : iso; draw(); };
  paths[iso] = p;
}
function mix(t) {
  const a = [255, 255, 255], b = [29, 42, 51];
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * t)).join()})`;
}
function draw() {
  for (const iso in paths) {
    const c = data[iso] ? data[iso].s[year] : "x";
    paths[iso].setAttribute("fill", c === "x" ? "url(#none)" : only ? mix(Math.pow(+c / 9, 1.35)) : INK);
    paths[iso].classList.toggle("on", iso === chosen);
  }
  $("yr").textContent = 1961 + 3 * year;
  $("toggle").textContent = only ? "Put the filled-in figures back" : "Show only what was reported";
  $("toggle").setAttribute("aria-pressed", only);
  const d = chosen && data[chosen], card = $("card");
  const n = (v, c = "") => `<span class="n ${c}">${v}</span>`;
  if (!chosen) {
    card.innerHTML = only
      ? `<strong>The world, reported</strong>${n(REPORTED[year] + "%", "r")}of the UN's crop figures for ${1961 + 3 * year} came from an official source.<br><br>Everything you just lost was filled in, or borrowed from another agency.`
      : `<strong>The world, as published</strong>${n("100%")}of the map is covered. Every country has its numbers.<br><br>Press the red button.`;
  } else if (!d) card.innerHTML = `<strong>${MAP[chosen][0]}</strong>No matching crop figures.`;
  else card.innerHTML = `<strong>${MAP[chosen][0]}</strong>${n(Math.round(100 - d.sil) + "%", "r")}of its crop figures for 2020 to 2024 came from an official source.` +
    (d.nr >= 100 && d.ng >= 100 ? `${n((d.fr / 10).toFixed(1) + "%")}of reported harvests since 1961 collapsed by a fifth or more.${n((d.fg / 10).toFixed(1) + "%", "r")}of its filled-in harvests did.`
      : `<br><br>It has too few ${d.nr < 100 ? "reported" : "filled-in"} harvests to compare the two kinds.`);
}
$("toggle").onclick = () => { only = !only; draw(); };
$("year").oninput = e => { year = +e.target.value; draw(); };
$("play").onclick = () => {
  if (timer) { clearInterval(timer); timer = null; $("play").textContent = "Play"; return; }
  only = true; if (year === 21) year = 0;
  $("play").textContent = "Pause"; $("year").value = year; draw();
  timer = setInterval(() => {
    year++; $("year").value = year; draw();
    if (year === 21) { clearInterval(timer); timer = null; $("play").textContent = "Play"; }
  }, 750);
};
draw();

// ---- game ----
const quiz = QUIZ.split("\n").map(l => { const [k, crop, area, v] = l.split("|"); return { k, crop, area, v: v.split(" ").map(Number) }; });
const short = { "Edible roots": "Roots", "Seed cotton, unginned": "Cotton", "Green corn (maize)": "Green maize", "Broad beans and horse beans, dry": "Broad beans", "Other tropical fruits, n.e.c.": "Other tropical fruits" };
const place = a => a.replace("Democratic People's Republic of Korea", "North Korea").replace(/ \((Plurinational State|Bolivarian Republic) of\)/, "");
let round = 0, score = 0;
function ask() {
  const pair = [quiz[2 * round], quiz[2 * round + 1]];
  if (Math.random() < .5) pair.reverse();
  const top = Math.max(...pair.flatMap(p => p.v));
  $("qt").textContent = `${round + 1} of 8: ${short[pair[0].crop] || pair[0].crop}`;
  $("pair").textContent = ""; $("say").textContent = ""; $("next").hidden = true;
  const buttons = pair.map((p, i) => {
    const b = document.createElement("button"); b.className = "pick"; b.setAttribute("aria-label", "Harvest " + "AB"[i]);
    const svg = add(b, "svg", { viewBox: "0 0 280 150" });
    add(svg, "line", { x1: 0, x2: 280, y1: 146, y2: 146, stroke: LINE });
    p.line = add(svg, "polyline", { points: p.v.map((v, j) => `${4 + j * 11.3},${146 - v / top * 134}`).join(" "), fill: "none", stroke: INK, "stroke-width": 2.5, "stroke-linejoin": "round" });
    const lab = document.createElement("span"); lab.className = "lab"; lab.textContent = "Harvest " + "AB"[i]; b.append(lab); p.lab = lab;
    $("pair").append(b); return b;
  });
  buttons.forEach((b, i) => b.onclick = () => {
    const right = pair[i].k === "G"; if (right) score++;
    pair.forEach((p, j) => {
      buttons[j].disabled = true; buttons[j].classList.add(p.k === "G" ? "g" : "r");
      if (p.k === "G") p.line.setAttribute("stroke", RED);
      p.lab.textContent = `${place(p.area)}: ${p.k === "G" ? "filled in" : "reported"}`;
    });
    $("say").textContent = (right ? "Right. " : "Wrong, that one was reported. ") +
      (round < 7 ? `${score} out of ${round + 1} so far.` : `You finished with ${score} out of 8. ${score > 5 ? "Once you have seen how calm they are, it is hard to stop seeing it." : "The filled-in ones are the calm ones."}`);
    $("next").textContent = round < 7 ? "Next pair" : "Play again"; $("next").hidden = false;
  });
}
$("next").onclick = () => { round++; if (round === 8) { round = 0; score = 0; } ask(); };
ask();

// ---- charts ----
const T = (s, x, y, t, o = {}) => add(s, "text", { x, y, "font-size": 15, ...o }, t);
{ // collapses by source
  const s = $("c1");
  [["Reported by a government", 13.3, INK], ["From another agency", 10.7, GREY], ["Estimated by the UN", 3.5, RED], ["Imputed by formula", 1.7, RED]].forEach(([l, v, c], i) => {
    const y = 8 + i * 46;
    T(s, 0, y + 21, l); add(s, "rect", { x: 200, y, width: v * 29, height: 32, fill: c });
    T(s, 200 + v * 29 + 8, y + 21, v + "%", { "font-weight": 700 });
  });
}
{ // drought timing: log points turned into per cent
  const s = $("c2"), pc = b => 100 * (Math.exp(b) - 1);
  const X = i => 70 + i * 118, Y = v => 40 + (8 - v) * 14.5;
  for (const v of [8, 4, 0, -4, -8]) { add(s, "line", { x1: 40, x2: 545, y1: Y(v), y2: Y(v), stroke: v ? LINE : INK }); T(s, 30, Y(v) + 5, (v > 0 ? "+" : "") + String(v).replace("-", "\u2212"), { "text-anchor": "end", fill: SOFT, "font-size": 14, style: "fill:" + SOFT }); }
  const series = [["reported", INK, [-.0048, .0014, -.0657, .0457, .0173], [.007, .0066, .0086, .008, .008]], ["filled in", RED, [-.0135, -.011, -.0085, -.0051, .0047], [.0085, .0109, .0121, .0101, .0126]]];
  for (const [, c, b, e] of series) {
    const up = b.map((v, i) => `${X(i)},${Y(pc(v + 1.96 * e[i]))}`), lo = b.map((v, i) => `${X(i)},${Y(pc(v - 1.96 * e[i]))}`).reverse();
    add(s, "polygon", { points: up.concat(lo).join(" "), fill: c, opacity: .13 });
  }
  for (const [, c, b] of series) {
    add(s, "polyline", { points: b.map((v, i) => `${X(i)},${Y(pc(v))}`).join(" "), fill: "none", stroke: c, "stroke-width": 3 });
    b.forEach((v, i) => add(s, "circle", { cx: X(i), cy: Y(pc(v)), r: 4.5, fill: c }));
  }
  ["Two years before", "Year before", "Drought", "Year after", "Two years after"].forEach((t, i) => T(s, X(i), 312, t, { "text-anchor": "middle", "font-size": 14, "font-weight": i === 2 ? 700 : 400 }));
  T(s, X(4) + 14, Y(pc(.0173)) - 1, "Reported", { "font-weight": 700 });
  T(s, X(4) + 14, Y(pc(.0047)) + 14, "Filled in", { "font-weight": 700, style: "fill:" + RED });
}
{ // harvest against reporting
  const s = $("c3"), X = v => 440 + v * 48;
  for (const v of [-4, -3, -2, -1, 0, 1, 2]) { add(s, "line", { x1: X(v), x2: X(v), y1: 10, y2: 160, stroke: v ? LINE : INK }); T(s, X(v), 182, (v > 0 ? "+" : "") + String(v).replace("-", "\u2212"), { "text-anchor": "middle", "font-size": 14, style: "fill:" + SOFT }); }
  [["Harvest", -2.8, .55, INK], ["Crops not reported, same year", -.55, .47, RED], ["Crops not reported, year after", -.72, .54, RED]].forEach(([l, v, e, c], i) => {
    const y = 36 + i * 48;
    T(s, 0, y + 5, l); add(s, "line", { x1: X(v - 1.96 * e), x2: X(v + 1.96 * e), y1: y, y2: y, stroke: c, "stroke-width": 3 }); add(s, "circle", { cx: X(v), cy: y, r: 7, fill: c });
  });
}
{ // the file against reported years
  const s = $("c4"), Y = v => 225 - (v - 6) * 23, L = 190, R = 430;
  add(s, "line", { x1: L, x2: L, y1: 40, y2: 225, stroke: LINE }); add(s, "line", { x1: R, x2: R, y1: 40, y2: 225, stroke: LINE });
  T(s, L, 22, "In the UN file", { "text-anchor": "middle", "font-weight": 700 }); T(s, R, 22, "In years they reported", { "text-anchor": "middle", "font-weight": 700 });
  [[11.8, 13.4, INK, "Other countries"], [7.6, 12.7, RED, "70 mostly silent countries"]].forEach(([a, b, c, l], i) => {
    add(s, "line", { x1: L, x2: R, y1: Y(a), y2: Y(b), stroke: c, "stroke-width": 3 });
    for (const [x, v] of [[L, a], [R, b]]) add(s, "circle", { cx: x, cy: Y(v), r: 6, fill: c });
    T(s, L - 14, Y(a) + 5, a + "%", { "text-anchor": "end", "font-weight": 700, style: "fill:" + c });
    T(s, R + 14, Y(b) + 5, b + "%", { "font-weight": 700, style: "fill:" + c });
    T(s, R + 66, Y(b) + 5 + (i ? 4 : -2), i ? "70 silent countries" : l, { style: "fill:" + c });
  });
}
