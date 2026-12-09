// Pull the old case-module text table (CT) out of index.html as JSON, before it is replaced.
const fs = require("fs");
const h = fs.readFileSync(process.argv[2], "utf8");
const a = h.indexOf("const CT = {");
const b = h.indexOf("}};\n// Tickers that have");
if (a < 0 || b < 0) throw new Error("markers not found");
const obj = eval("(" + h.slice(a + "const CT = ".length, b + 2) + ")");
fs.writeFileSync(process.argv[3], JSON.stringify(obj, null, 1));
console.log(Object.keys(obj.en).length, "keys");
