# Signal frontend

React + TypeScript client with MobX stores for the AI Intelligence Hub backend.

## Run locally

```bash
cp .env.example .env
npm install
npm run dev
```

Set `VITE_API_BASE_URL` to the backend API root, such as `http://localhost:8000/api`. The backend must allow the Vite origin through CORS.

## Structure

- `src/services/` contains the typed API client and endpoint modules.
- `src/stores/` contains MobX authentication and workspace state.
- `src/components/` contains the app shell and shared UI.
- `src/routes/` contains route definitions and authentication guards.
- `src/pages/` contains login, registration, news, research, search, preferences, and notifications screens.
