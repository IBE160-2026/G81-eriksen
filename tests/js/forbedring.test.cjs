// Test av tegntellingen i forbedring.js (FR-4, AR-18). Bruker Node sin innebygde testkjører og
// ingen avhengigheter: `node --test tests/js/forbedring.test.cjs`. Filen lastes i en tom kontekst
// med tomme erstatninger for document og window, så resten av skriptet ikke gjør noe.
// Tilfellene ligger i tests/fixtures/onske_tegn.json og brukes også av Python-testen
// (tests/domene/test_onske.py), så JS og serveren teller likt.
"use strict";

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const rot = path.join(__dirname, "..", "..");

function lastForbedring() {
  const kilde = fs.readFileSync(path.join(rot, "turforslag", "static", "forbedring.js"), "utf8");
  const modul = { exports: {} };
  const ingenting = () => {};
  const kontekst = {
    module: modul,
    document: {
      addEventListener: ingenting,
      querySelector: () => null,
      querySelectorAll: () => [],
      getElementById: () => null,
      activeElement: null,
    },
    window: { addEventListener: ingenting },
    location: { hash: "" },
  };
  vm.runInNewContext(kilde, kontekst);
  return modul.exports;
}

const tilfeller = JSON.parse(
  fs.readFileSync(path.join(rot, "tests", "fixtures", "onske_tegn.json"), "utf8")
);

test("forbedring.js laster uten document og gir fra seg antallTegn", () => {
  assert.strictEqual(typeof lastForbedring().antallTegn, "function");
});

for (const { tekst, forventet } of tilfeller) {
  test("antallTegn(" + JSON.stringify(tekst).slice(0, 40) + ") = " + forventet, () => {
    assert.strictEqual(lastForbedring().antallTegn(tekst), forventet);
  });
}

test("tilfellene dekker emoji, linjeskift, mellomrom og grensen på 200", () => {
  const lengder = tilfeller.map((t) => t.forventet);
  assert.ok(lengder.includes(200) && lengder.includes(201));
  assert.ok(tilfeller.some((t) => t.tekst.includes("\r\n")));
  assert.ok(tilfeller.some((t) => t.tekst.includes("😀")));
  assert.ok(tilfeller.some((t) => t.tekst.includes(" ")));
});
