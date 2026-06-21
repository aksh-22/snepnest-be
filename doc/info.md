# Photo Organizer — Backend

## Tech
Python + FastAPI + CLIP (ViT-B/32)

---

## Modules

### 1. CLIP Engine
- CLIP model load karo on startup
- Single image ka embedding generate karo
- Batch images ka embedding generate karo

### 2. Reference Manager
- Category ke liye reference embedding generate karo (3-4 sample images ka average)
- Reference embedding disk pe save karo (.npy)
- Saved references load karo on startup

### 3. Similarity Engine
- Do embeddings ke beech cosine similarity calculate karo
- Ek image embedding ko saari categories ke references se compare karo
- Best matching category return karo (threshold ke upar ho tabhi)

### 4. API Routes
- `GET /health` — server alive check
- `GET /categories` — available categories list
- `POST /reference/generate` — naya category reference banao (body: category name + base64 images)
- `POST /scan` — batch of images scan karo (body: base64 images array + optional threshold)

---

## Data Flow

```
Startup
  └── References folder se saare .npy files load karo

POST /reference/generate
  └── Sample images → CLIP embeddings → average → save as category.npy

POST /scan
  └── Images → CLIP embeddings → compare with each category reference
      └── Best match above threshold → assign category
      └── Nothing matched → "unknown"
      └── Return { category: [indices] }
```

---

## Notes
- Model ek baar load hota hai startup pe — har request pe load mat karo
- Threshold default 0.80 rakho, baad mein tune karna
- Naya category add karna = sirf `/reference/generate` call — no code change