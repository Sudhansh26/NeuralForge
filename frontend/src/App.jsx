import { useState } from 'react'
import axios from 'axios'
import {
  SandpackCodeEditor,
  SandpackFileExplorer,
  SandpackLayout,
  SandpackPreview,
  SandpackProvider,
} from '@codesandbox/sandpack-react'
import {
  AlertCircle,
  CheckCircle2,
  FileCode2,
  Loader2,
  Play,
  Sparkles,
  TerminalSquare,
} from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const starterPrompts = [
  'Create a modern SaaS landing page with pricing',
  'Build a polished todo productivity dashboard',
  'Make a booking calendar for a salon',
  'Build a quiz game with score tracking',
]

const progressSteps = [
  'Prompt received',
  'Generating React files',
  'Mapping files into Sandpack',
  'Starting browser preview',
]

const initialFiles = {
  '/src/App.jsx': {
    code: `import './App.css'

export default function App() {
  return (
    <main className="empty-preview">
      <p>NeuralForge sandbox</p>
      <h1>Generated apps run here</h1>
      <span>Describe an app, generate files, then edit them live.</span>
    </main>
  )
}
`,
  },

  '/src/App.css': {
    code: `.empty-preview {
  min-height: 100vh;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 12px;
  padding: 48px;
  color: #e5eefc;
  background: #0b1020;
  font-family: Inter, system-ui, sans-serif;
  text-align: center;
}

.empty-preview p {
  margin: 0;
  color: #7dd3fc;
  font-weight: 800;
  text-transform: uppercase;
}

.empty-preview h1 {
  margin: 0;
  font-size: clamp(2.5rem, 8vw, 5rem);
  line-height: 0.95;
}

.empty-preview span {
  color: #94a3b8;
}
`,
  },

  '/src/main.jsx': {
    code: `import React from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
`,
    hidden: true,
  },

  '/index.html': {
    code: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Generated App</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
`,
    hidden: true,
  },
}

function App() {
  const [prompt, setPrompt] = useState('')
  const [project, setProject] = useState(null)
  const [sandpackFiles, setSandpackFiles] = useState(initialFiles)
  const [status, setStatus] = useState('idle')
  const [error, setError] = useState('')
  const [completedSteps, setCompletedSteps] = useState([])

  const projectName = project?.project_name || 'Browser Sandbox'

  const fileCount = Object.keys(sandpackFiles).filter(
    (path) => !sandpackFiles[path].hidden,
  ).length

  async function generateProject() {
    const trimmedPrompt = prompt.trim()

    if (!trimmedPrompt || status === 'loading') {
      return
    }

    setStatus('loading')
    setError('')
    setProject(null)
    setCompletedSteps(['Prompt received'])

    try {
      const response = await axios.post(`${API_URL}/generate`, {
        prompt: trimmedPrompt,
      })

      const generatedProject = response.data.project

      if (!generatedProject?.files?.length) {
        throw new Error('Backend returned no generated files.')
      }

      setCompletedSteps([
        'Prompt received',
        'Generating React files',
      ])

      const mappedFiles = mapFilesToSandpack(
        generatedProject.files,
      )

      setCompletedSteps([
        'Prompt received',
        'Generating React files',
        'Mapping files into Sandpack',
      ])

      setProject(generatedProject)
      setSandpackFiles(mappedFiles)

      setCompletedSteps(progressSteps)
      setStatus('ready')
    } catch (err) {
      const message =
        err.response?.data?.error ||
        err.message ||
        'Generation failed.'

      setError(message)
      setStatus('error')
    }
  }

  return (
    <main className="app-shell">
      <aside className="control-panel">
        <a className="brand" href="/">
          <span className="brand-mark">
            <Sparkles size={22} />
          </span>

          <span>
            <strong>NeuralForge</strong>
            <small>Browser-native AI builder</small>
          </span>
        </a>

        <section className="prompt-card">
          <div className="panel-heading">
            <p>Prompt</p>
            <span>{prompt.length}/700</span>
          </div>

          <textarea
            value={prompt}
            onChange={(event) =>
              setPrompt(event.target.value.slice(0, 700))
            }
            placeholder="Describe the React app you want to generate..."
          />

          <button
            className="generate-button"
            type="button"
            disabled={!prompt.trim() || status === 'loading'}
            onClick={generateProject}
          >
            {status === 'loading' ? (
              <Loader2 className="spin" size={18} />
            ) : (
              <Play size={18} />
            )}

            {status === 'loading'
              ? 'Generating...'
              : 'Generate app'}
          </button>
        </section>

        <section className="suggestion-card">
          <p>Try one</p>

          {starterPrompts.map((item) => (
            <button
              type="button"
              key={item}
              onClick={() => setPrompt(item)}
            >
              {item}
            </button>
          ))}
        </section>

        <section className="status-card">
          <div className="panel-heading">
            <p>Build status</p>
            <span>
              {completedSteps.length}/{progressSteps.length}
            </span>
          </div>

          <div className="timeline">
            {progressSteps.map((step, index) => {
              const done = completedSteps.includes(step)

              const active =
                status === 'loading' &&
                index === completedSteps.length

              return (
                <div
                  className={
                    done
                      ? 'step done'
                      : active
                        ? 'step active'
                        : 'step'
                  }
                  key={step}
                >
                  <span>
                    {done ? (
                      <CheckCircle2 size={16} />
                    ) : active ? (
                      <Loader2
                        className="spin"
                        size={16}
                      />
                    ) : (
                      index + 1
                    )}
                  </span>

                  <p>{step}</p>
                </div>
              )
            })}
          </div>

          {error ? (
            <div className="error-box">
              <AlertCircle size={17} />
              <span>{error}</span>
            </div>
          ) : null}
        </section>

        <section className="architecture-card">
          <p>Execution model</p>

          <strong>
            Backend generates JSON. Sandpack runs React in the browser.
          </strong>

          <span>
            No subprocess, no per-user Vite server, no localhost
            preview dependency.
          </span>
        </section>
      </aside>

      <section className="workspace">
        <header className="workspace-header">
          <div>
            <p className="eyebrow">
              Browser execution environment
            </p>

            <h1>{projectName}</h1>
          </div>

          <div className="workspace-meta">
            <span
              className={
                status === 'loading'
                  ? 'status-pill active'
                  : 'status-pill'
              }
            >
              {status === 'loading' ? (
                <Loader2 className="spin" size={16} />
              ) : (
                <CheckCircle2 size={16} />
              )}

              {status === 'loading'
                ? 'Generating'
                : 'Ready'}
            </span>

            <span>
              <FileCode2 size={16} />
              {fileCount} files
            </span>

            <span>
              <TerminalSquare size={16} />
              Sandpack React
            </span>
          </div>
        </header>

        {/* IMPORTANT:
            Do NOT give SandpackProvider a dynamic key.
            This keeps the browser environment alive instead
            of destroying and recreating it after every generation.
        */}
        <SandpackProvider
          template="vite-react"
          files={sandpackFiles}
          theme="dark"
          options={{
            activeFile: '/src/App.jsx',
            visibleFiles: getVisibleFiles(sandpackFiles),
            recompileMode: 'delayed',
            recompileDelay: 450,
          }}
        >
          <SandpackLayout className="sandpack-shell">
            <div className="files-pane">
              <div className="pane-title">
                Files
              </div>

              <SandpackFileExplorer />
            </div>

            <div className="editor-pane">
              <div className="pane-title">
                Code editor
              </div>

              <SandpackCodeEditor
                showTabs
                showLineNumbers
                showInlineErrors
                wrapContent
                closableTabs={false}
              />
            </div>

            <div className="preview-pane">
              <div className="pane-title">
                Live preview
              </div>

              <SandpackPreview
                showOpenInCodeSandbox={false}
                showRefreshButton
                showNavigator
              />
            </div>
          </SandpackLayout>
        </SandpackProvider>
      </section>
    </main>
  )
}

function mapFilesToSandpack(files) {
  const mappedFiles = {
    ...initialFiles,
  }

  for (const file of files) {
    if (
      !file.path ||
      typeof file.content !== 'string'
    ) {
      continue
    }

    const normalizedPath = normalizeSandpackPath(
      file.path,
    )

    mappedFiles[normalizedPath] = {
      code: file.content,
    }
  }

  // Keep NeuralForge's own entry files.
  // The generated project only controls its application files.
  mappedFiles['/src/main.jsx'] =
    initialFiles['/src/main.jsx']

  mappedFiles['/index.html'] =
    initialFiles['/index.html']

  return mappedFiles
}

function normalizeSandpackPath(path) {
  const normalized = path
    .replace(/\\/g, '/')
    .replace(/^\/+/, '')

  return `/${normalized}`
}

function getVisibleFiles(files) {
  return Object.entries(files)
    .filter(([, value]) => !value.hidden)
    .map(([path]) => path)
}

export default App
