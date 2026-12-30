import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const source = await readFile(new URL("../src/App.tsx", import.meta.url), "utf8");

test("o botão Google usa navegação de página para o endpoint da API", () => {
  assert.match(source, /export function GoogleLoginButton/);
  assert.match(source, /window\.location\.assign\(url\)/);
  assert.match(source, /navigate\(`\$\{API\}\/auth\/google`\)/);
});

test("o componente de login renderiza o botão Google reutilizável", () => {
  assert.match(source, /<GoogleLoginButton \/>/);
  assert.doesNotMatch(source, /GoogleLoginButton[\s\S]{0,500}apiFetch\(`\$\{API\}\/auth\/google`/);
});
