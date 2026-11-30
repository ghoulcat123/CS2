// Offline MCP handshake/catalog only. Never calls a sports API or prints tool content.
import { createRequire } from 'node:module';
import { realpathSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const root = resolve(import.meta.dirname, '..');
const require = createRequire(pathToFileURL(realpathSync(resolve(root, '.tools/cito-mcp/node_modules/cito-mcp/dist/index.js'))));
const { Client } = await import(pathToFileURL(require.resolve('@modelcontextprotocol/sdk/client/index.js')));
const { StdioClientTransport } = await import(pathToFileURL(require.resolve('@modelcontextprotocol/sdk/client/stdio.js')));
const client = new Client({ name: 'private-cito-setup-check', version: '1.0.0' });
const transport = new StdioClientTransport({
  command: resolve(root, '.venv/Scripts/python.exe'),
  args: [resolve(root, 'scripts/run_cito_mcp.py'), '--node', process.execPath],
  cwd: root,
  stderr: 'ignore',
});
const timer = setTimeout(() => process.exit(2), 20000);
try {
  await client.connect(transport);
  const catalog = await client.listTools();
  const staticResult = await client.callTool({ name: 'list_capabilities', arguments: { game: 'cs2' } });
  console.log(JSON.stringify({
    mcp_handshake: true,
    advertised_tools: catalog.tools.length,
    static_capabilities_ok: !staticResult.isError,
    authenticated_api_requests: 0,
  }));
} catch {
  console.log(JSON.stringify({ mcp_handshake: false, authenticated_api_requests: 0 }));
  process.exitCode = 1;
} finally {
  clearTimeout(timer);
  await client.close();
}
