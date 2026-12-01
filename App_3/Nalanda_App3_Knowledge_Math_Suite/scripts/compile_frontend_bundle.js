const fs = require("fs");
const path = require("path");
const babel = require("/usr/share/nodejs/@babel/core");

const SRC_DIR = path.resolve(__dirname, "../frontend/src");
const BUNDLE_PATH = path.resolve(__dirname, "../backend/static/assets/index-BzSdJeED.js");

function collectFiles(dir, baseDir = dir, acc = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      collectFiles(full, baseDir, acc);
    } else if (/\.(ts|tsx)$/.test(entry.name) && !entry.name.endsWith(".d.ts")) {
      const rel = "./" + path.relative(baseDir, full).replace(/\\/g, "/").replace(/\.(ts|tsx)$/, "");
      acc.push({ full, rel });
    }
  }
  return acc;
}

const files = collectFiles(SRC_DIR).sort((a, b) => a.rel.localeCompare(b.rel));
console.log(`Compiling ${files.length} TypeScript/React modules from ${SRC_DIR}...`);

const moduleEntries = [];
for (const f of files) {
  const rawCode = fs.readFileSync(f.full, "utf8");
  if (f.rel === "./main") {
    // Strip CSS import in main.tsx so runtime CommonJS loader doesn't try to require('./index.css')
    const cleaned = rawCode.replace(/import\s+['"]\.\/index\.css['"];?/g, "");
    const res = babel.transformSync(cleaned, {
      filename: f.full,
      presets: [
        ["/usr/share/nodejs/@babel/preset-typescript", { isTSX: true, allExtensions: true }],
        ["/usr/share/nodejs/@babel/preset-react", { runtime: "classic" }]
      ],
      plugins: ["/usr/share/nodejs/@babel/plugin-transform-modules-commonjs"],
      compact: false
    });
    moduleEntries.push(`  ${JSON.stringify(f.rel)}: function(module, exports, require) {\n${res.code}\n  }`);
  } else {
    const res = babel.transformSync(rawCode, {
      filename: f.full,
      presets: [
        ["/usr/share/nodejs/@babel/preset-typescript", { isTSX: true, allExtensions: true }],
        ["/usr/share/nodejs/@babel/preset-react", { runtime: "classic" }]
      ],
      plugins: ["/usr/share/nodejs/@babel/plugin-transform-modules-commonjs"],
      compact: false
    });
    moduleEntries.push(`  ${JSON.stringify(f.rel)}: function(module, exports, require) {\n${res.code}\n  }`);
  }
}

const bundleText = fs.readFileSync(BUNDLE_PATH, "utf8");
const startMarker = "const __modules = {";
const endMarker = "const __cache = {};";
const startIdx = bundleText.indexOf(startMarker);
const endIdx = bundleText.lastIndexOf(endMarker);

if (startIdx === -1 || endIdx === -1 || endIdx <= startIdx) {
  throw new Error(`Could not locate module markers in ${BUNDLE_PATH}`);
}

const prefix = bundleText.slice(0, startIdx);
const suffix = bundleText.slice(endIdx);
const newModulesBlock = `const __modules = {\n${moduleEntries.join(",\n")}\n};\n\n`;
const updatedBundle = prefix + newModulesBlock + suffix;

fs.writeFileSync(BUNDLE_PATH, updatedBundle, "utf8");
console.log(`Successfully compiled ${files.length} modules into ${BUNDLE_PATH} (${updatedBundle.length} bytes).`);
