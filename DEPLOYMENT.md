# NeuralForge Deployment

NeuralForge uses a split deployment:

- `backend/`: FastAPI + LangGraph + Groq JSON generator on Hugging Face Spaces
- `frontend/`: React + Vite + Sandpack browser runtime on Vercel

The backend does not run generated apps. It only returns generated files as JSON.
The frontend maps those files into Sandpack and runs the preview in the browser.

## 1. Test Locally

Backend:

```powershell
cd C:\Users\sudha\OneDrive\Desktop\ai_eng_project\NeuralForge
.\venv\Scripts\uvicorn.exe backend.app:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd C:\Users\sudha\OneDrive\Desktop\ai_eng_project\NeuralForge\frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## 2. Deploy Backend To Hugging Face Spaces

Create a new Hugging Face Space:

- Space SDK: `Docker`
- Visibility: public or private, your choice

Upload/push the full repo, or at minimum make sure the Space has:

```text
Dockerfile
backend/app.py
backend/requirements.txt
backend/agents/
backend/graph/
backend/prompts/
backend/services/
```

In Space settings, add secrets/environment variables:

```text
GROQ_API_KEY=your_groq_key
ENABLE_PREVIEW_SERVER=false
```

The Docker app listens on port `7860`.

After it builds, your backend URL will look like:

```text
https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space
```

Test:

```text
https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space/docs
```

## 3. Deploy Frontend To Vercel

Push this repo to GitHub.

In Vercel:

- Import GitHub repo
- Framework Preset: `Vite`
- Root Directory: `frontend`
- Build Command: `npm run build`
- Output Directory: `dist`

Add environment variable:

```text
VITE_API_URL=https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space
```

Then deploy.

## 4. Important Notes

- Do not set `GROQ_API_KEY` in Vercel. It belongs only in the backend.
- Do not run generated apps with `npm run dev`.
- Sandpack runs generated React apps inside the browser.
- FastAPI CORS already allows localhost and `*.vercel.app`.

## 5. Common Problems

If Vercel generation fails:

- Check `VITE_API_URL` points to the Hugging Face backend URL.
- Make sure there is no trailing `/generate` in `VITE_API_URL`.
- Redeploy Vercel after changing env vars.

If Hugging Face backend fails:

- Open the Space logs.
- Confirm `GROQ_API_KEY` exists in Space settings.
- Confirm the Dockerfile starts `uvicorn backend.app:app`.
- Visit `/docs` to confirm FastAPI is running.
