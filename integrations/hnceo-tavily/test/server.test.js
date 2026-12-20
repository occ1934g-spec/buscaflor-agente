import test from "node:test";
import assert from "node:assert/strict";
import { createServer } from "../src/server.js";

test("health endpoint reports service status without credentials", async () => {
  const server = createServer();
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  try {
    const response = await fetch(`http://127.0.0.1:${address.port}/health`);
    assert.equal(response.status, 200);
    assert.deepEqual(await response.json(), { ok: true, service: "hnceo-tavily", version: "1.0.0" });
  } finally {
    await new Promise(resolve => server.close(resolve));
  }
});

test("protected routes reject missing credentials", async () => {
  const oldTavily = process.env.TAVILY_API_KEY;
  const oldHnceo = process.env.HNCEO_API_TOKEN;
  process.env.TAVILY_API_KEY = "test-tavily";
  process.env.HNCEO_API_TOKEN = "test-hnceo-token";
  const server = createServer();
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  try {
    const response = await fetch(`http://127.0.0.1:${address.port}/api/search`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ query: "test" })
    });
    assert.equal(response.status, 401);
  } finally {
    await new Promise(resolve => server.close(resolve));
    if (oldTavily === undefined) delete process.env.TAVILY_API_KEY; else process.env.TAVILY_API_KEY = oldTavily;
    if (oldHnceo === undefined) delete process.env.HNCEO_API_TOKEN; else process.env.HNCEO_API_TOKEN = oldHnceo;
  }
});
