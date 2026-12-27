# Frontend

Next.js App Router frontend for Spec Detective. It runs on `http://localhost:3001` and calls the Backend at `http://localhost:8001` by default.

## Run locally

```powershell
npm ci
Copy-Item ..\.env.example .env.local
npm run dev -- --hostname 127.0.0.1 --port 3001
```

## Check and test

```powershell
npm run lint
npm run build
npx playwright install chromium
npm run test:e2e
```

Playwright starts the Backend on port `8001` and the Frontend on port `3001` for its end-to-end tests. See the root README for Backend setup and environment details.
