// P5 re-run: printguard.js's brand rule on 12 brand lists (A's list), run in a vm with fake globals.
const fs = require("fs"), vm = require("vm");
const src = fs.readFileSync(process.argv[2], "utf8");
const lists = [
  ["Chrome 158", [{brand:"Google Chrome",version:"158"},{brand:"Chromium",version:"158"},{brand:"Not.A/Brand",version:"24"}], true],
  ["CfT 158 measured", [{brand:"Not.A/Brand",version:"24"},{brand:"Chromium",version:"158"}], true],
  ["Edge 131", [{brand:"Microsoft Edge",version:"131"},{brand:"Chromium",version:"131"}], true],
  ["Chromium 130", [{brand:"Chromium",version:"130"}], false],
  ["Chrome without Chromium", [{brand:"Google Chrome",version:"158"}], false],
  ["no userAgentData", null, false],
  ["empty brands", [], false],
  ["brands not an array", "Chromium", false],
  ["non-numeric", [{brand:"Chromium",version:"abc"}], false],
  ["131.0.1", [{brand:"Chromium",version:"131.0.1"}], true],
  ["lowercase chromium", [{brand:"chromium",version:"158"}], false],
  ["throwing getter", "THROW", false],
];
let mism = 0;
for (const [name, brands, want] of lists) {
  const cls = new Set();
  const nav = {};
  if (brands === "THROW") Object.defineProperty(nav, "userAgentData", {get(){ throw new Error("x"); }});
  else if (brands !== null) nav.userAgentData = {brands};
  const ctx = {navigator: nav, document: {documentElement: {classList: {add: c => cls.add(c)}}},
               window: {addEventListener(){}, scrollX:0, scrollY:0, scrollTo(){}, getSelection(){ return null; }}};
  vm.runInNewContext(src, ctx);
  const got = cls.has("sf-print-marks");
  if (got !== want) { mism++; console.log("MISMATCH", name, got, want); }
}
console.log("lists", lists.length, "mismatches", mism);
