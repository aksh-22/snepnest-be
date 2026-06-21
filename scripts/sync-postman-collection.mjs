import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, '..');
const resourcesPath = path.join(rootDir, '.postman', 'resources.yaml');
const collectionPath = path.join(
  rootDir,
  'postman',
  'collections',
  'snapnest-be.postman_collection.json',
);
const environmentPath = path.join(
  rootDir,
  'postman',
  'environments',
  'snapnest-be-local.postman_environment.json',
);

const POSTMAN_API_BASE_URL = 'https://api.getpostman.com';
const apiKey = process.env.POSTMAN_API_KEY;

if (!apiKey) {
  console.error('Missing POSTMAN_API_KEY. Export it before running this script.');
  process.exit(1);
}

const collection = JSON.parse(await readFile(collectionPath, 'utf8'));
const resourcesYaml = await readFile(resourcesPath, 'utf8');
const workspaceId = resourcesYaml.match(/^\s*id:\s*([^\s#]+)/m)?.[1];

if (!workspaceId) {
  console.error('Could not find workspace.id in .postman/resources.yaml.');
  process.exit(1);
}

async function postmanFetch(pathname, options = {}) {
  const response = await fetch(`${POSTMAN_API_BASE_URL}${pathname}`, {
    ...options,
    headers: {
      'X-Api-Key': apiKey,
      'Content-Type': 'application/json',
      ...(options.headers ?? {}),
    },
  });

  const text = await response.text();
  const body = text ? JSON.parse(text) : {};

  if (!response.ok) {
    throw new Error(
      `Postman API ${response.status} ${response.statusText}: ${JSON.stringify(body)}`,
    );
  }

  return body;
}

const collections = await postmanFetch(`/collections?workspace=${workspaceId}`);
const existing = collections.collections?.find(
  (candidate) => candidate.name === collection.info.name,
);

if (existing) {
  await postmanFetch(`/collections/${existing.uid}`, {
    method: 'PUT',
    body: JSON.stringify({ collection }),
  });
  console.log(`Updated Postman collection "${collection.info.name}" (${existing.uid})`);
} else {
  const created = await postmanFetch(`/collections?workspace=${workspaceId}`, {
    method: 'POST',
    body: JSON.stringify({ collection }),
  });
  console.log(
    `Created Postman collection "${collection.info.name}" (${created.collection?.uid})`,
  );
}

let fileEnvironment;
try {
  fileEnvironment = JSON.parse(await readFile(environmentPath, 'utf8'));
} catch {
  fileEnvironment = null;
}

if (fileEnvironment?.name && Array.isArray(fileEnvironment.values)) {
  const environmentPayload = {
    environment: {
      name: fileEnvironment.name,
      values: fileEnvironment.values.map((entry) => {
        const row = {
          key: entry.key,
          value: entry.value ?? '',
          enabled: entry.enabled !== false,
          type: entry.type === 'secret' ? 'secret' : 'default',
        };
        if (entry.description) {
          row.description = entry.description;
        }
        return row;
      }),
    },
  };

  const environmentList = await postmanFetch(
    `/environments?workspace=${workspaceId}`,
  );
  const existingEnvironment = environmentList.environments?.find(
    (candidate) => candidate.name === fileEnvironment.name,
  );

  if (existingEnvironment) {
    await postmanFetch(`/environments/${existingEnvironment.uid}`, {
      method: 'PUT',
      body: JSON.stringify(environmentPayload),
    });
    console.log(
      `Updated Postman environment "${fileEnvironment.name}" (${existingEnvironment.uid})`,
    );
  } else {
    const createdEnvironment = await postmanFetch(
      `/environments?workspace=${workspaceId}`,
      {
        method: 'POST',
        body: JSON.stringify(environmentPayload),
      },
    );
    console.log(
      `Created Postman environment "${fileEnvironment.name}" (${createdEnvironment.environment?.uid})`,
    );
  }
} else {
  console.warn(
    'Skipped Postman environment sync (missing postman/environments/snapnest-be-local.postman_environment.json or invalid shape).',
  );
}
