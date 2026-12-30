"""Regression: typewriter reveals complete graphemes, not isolated code points."""
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Minimal DOM/timeline double: execute the actual MG preset and inspect the
# elements and scheduled reveal times, without downloading a video renderer.
SCRIPT = r"""
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
class Element {
  constructor() { this.children = []; this.style = {}; this.className = ""; }
  appendChild(child) { this.children.push(child); }
  insertBefore(child, ref) { this.children.splice(this.children.indexOf(ref), 0, child); }
}
const events = [];
const tl = {
  set(el, props, time) { events.push({el, props, time}); },
  fromTo() {}, to() {}
};
const ctx = {window: {}, document: {createElement: () => new Element()}, gsap: {set() {}}};
vm.runInNewContext(fs.readFileSync(process.argv[1], "utf8"), ctx);
const sample = JSON.parse(process.argv[2]);
const root = ctx.window.MG({layer: new Element(), stage: new Element()}, tl)
  .introType({lines: sample.lines});
const glyphs = root.children.flatMap(row => row.children)
  .filter(el => el.className === "mg-ty-c");
assert.deepEqual(glyphs.map(el => el.textContent.replace(/\u00a0/g, " ")), sample.expected);
const times = events.filter(e => glyphs.includes(e.el) && e.props.autoAlpha === 1).map(e => e.time);
assert.equal(times.length, glyphs.length);
assert.ok(times.every((t, i) => i === 0 || t > times[i - 1]));
if (sample.times) times.forEach((t, i) => assert.ok(Math.abs(t - sample.times[i]) < 1e-9));
"""

@unittest.skipUnless(shutil.which("node"), "Node.js is required for the motion graphics regression")
class IntroTypeGraphemes(unittest.TestCase):
    def check(self, lines, expected, times=None):
        import json
        result = subprocess.run(
            ["node", "-e", SCRIPT, str(ROOT / "hieu-ung/thu-vien/mg.js"),
             json.dumps({"lines": lines, "expected": expected, "times": times})],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_hindi_vowel_signs_and_conjuncts(self):
        self.check(["हिन्दी में", "शिक्षा"], ["हि", "न्दी", " ", "में", "शि", "क्षा"])

    def test_english_letters_spaces_and_timing(self):
        self.check(["Hi all"], list("Hi all"),
                   [0.2 + i * 0.055 for i in range(6)])

    def test_hindi_shop_name_long_word_and_mixed_units(self):
        self.check(["आनंद रसोई", "पारंपरिक चावल ५०० g"],
                   ["आ", "नं", "द", " ", "र", "सो", "ई",
                    "पा", "रं", "प", "रि", "क", " ", "चा", "व", "ल",
                    " ", "५", "०", "०", " ", "g"])

    def test_hindi_nukta_and_conjuncts(self):
        self.check(["कक्षा में पढ़ाई"], ["क", "क्षा", " ", "में", " ", "प", "ढ़ा", "ई"])

    def test_nfc_and_emoji_sequence(self):
        self.check(["Cafe\u0301 👩‍💻"], ["C", "a", "f", "é", " ", "👩‍💻"])


if __name__ == "__main__":
    unittest.main()
