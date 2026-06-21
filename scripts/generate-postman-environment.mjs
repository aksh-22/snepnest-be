import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, '..');
const manifestPath = path.join(rootDir, 'postman', 'api.manifest.json');
const outputPath = path.join(
  rootDir,
  'postman',
  'environments',
  'snapnest-be-local.postman_environment.json',
);

const manifest = JSON.parse(await readFile(manifestPath, 'utf8'));
const envConfig = manifest.environment;

if (!envConfig?.name) {
  console.warn('Skipping environment: api.manifest.json has no environment.name.');
  process.exit(0);
}

const values = [];

for (const entry of envConfig.values ?? []) {
  if (!entry?.key) {
    continue;
  }
  const row = {
    key: entry.key,
    value: String(entry.value ?? ''),
    enabled: entry.enabled !== false,
    type: entry.type === 'secret' ? 'secret' : 'default',
  };
  if (entry.description) {
    row.description = entry.description;
  }
  values.push(row);
}

const seen = new Set(values.map((v) => v.key));
if (manifest.baseUrlVariable && !seen.has(manifest.baseUrlVariable)) {
  values.unshift({
    key: manifest.baseUrlVariable,
    value: String(manifest.baseUrlDefault ?? ''),
    enabled: true,
    type: 'default',
    description: 'API base URL (no trailing slash).',
  });
}

const environment = {
  name: envConfig.name,
  values,
};

await mkdir(path.dirname(outputPath), { recursive: true });
await writeFile(outputPath, `${JSON.stringify(environment, null, 2)}\n`);

console.log(`Generated ${path.relative(rootDir, outputPath)}`);
