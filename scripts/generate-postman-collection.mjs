/**
 * Generates postman/collections/snapnest-be.postman_collection.json from
 * postman/api.manifest.json. See manifest `_conventions.requestNames` — do not
 * suffix request names with (GET), (POST), etc.
 */
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, '..');
const manifestPath = path.join(rootDir, 'postman', 'api.manifest.json');
const outputPath = path.join(
  rootDir,
  'postman',
  'collections',
  'snapnest-be.postman_collection.json',
);

const manifest = JSON.parse(await readFile(manifestPath, 'utf8'));

const METHOD_IN_REQUEST_NAME = /\s\((?:GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\)$/i;

function assertRequestNaming(requests) {
  for (const request of requests) {
    if (METHOD_IN_REQUEST_NAME.test(request.name ?? '')) {
      throw new Error(
        `Request "${request.name}" must not include an HTTP method suffix. ` +
          'See postman/api.manifest.json `_conventions.requestNames`.',
      );
    }
  }
}

function trimSlashes(value) {
  return value.replace(/^\/+|\/+$/g, '');
}

function buildUrl(requestPath, requestQuery) {
  const cleanPath = trimSlashes(requestPath);
  const raw = cleanPath
    ? `{{${manifest.baseUrlVariable}}}/${cleanPath}`
    : `{{${manifest.baseUrlVariable}}}`;

  const url = {
    raw,
    host: [`{{${manifest.baseUrlVariable}}}`],
    path: cleanPath ? cleanPath.split('/') : [],
  };

  if (Array.isArray(requestQuery) && requestQuery.length) {
    const qs = new URLSearchParams(
      requestQuery.map((q) => [String(q.key), String(q.value ?? '')]),
    ).toString();
    url.query = requestQuery;
    url.raw = `${raw}?${qs}`;
  }

  return url;
}

function buildRequestItem(request) {
  const item = {
    name: request.name,
    request: {
      method: request.method,
      header: request.headers ?? [],
      url: buildUrl(request.path, request.query),
      description: request.description ?? '',
    },
  };

  if (request.body) {
    item.request.body = request.body;
  }

  if (request.tests?.length) {
    item.event = [
      {
        listen: 'test',
        script: {
          type: 'text/javascript',
          exec: request.tests,
        },
      },
    ];
  }

  return item;
}

function buildItems(requests) {
  const folders = new Map();
  const rootItems = [];

  for (const request of requests) {
    const item = buildRequestItem(request);

    if (!request.folder) {
      rootItems.push(item);
      continue;
    }

    if (!folders.has(request.folder)) {
      folders.set(request.folder, { name: request.folder, item: [] });
    }

    folders.get(request.folder).item.push(item);
  }

  return [...folders.values(), ...rootItems];
}

assertRequestNaming(manifest.requests);

const collection = {
  info: {
    name: manifest.collectionName,
    description: manifest.description,
    schema:
      'https://schema.getpostman.com/json/collection/v2.1.0/collection.json',
  },
  item: buildItems(manifest.requests),
  variable: [
    {
      key: manifest.baseUrlVariable,
      value: manifest.baseUrlDefault,
      type: 'string',
    },
  ],
};

await mkdir(path.dirname(outputPath), { recursive: true });
await writeFile(outputPath, `${JSON.stringify(collection, null, 2)}\n`);

console.log(`Generated ${path.relative(rootDir, outputPath)}`);
