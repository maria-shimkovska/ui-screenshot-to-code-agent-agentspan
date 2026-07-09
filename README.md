# Component Forge

![Component Forge](component-forge-github-video-banner.gif)

An AI agent that takes a screenshot of a UI component and generates the React + TypeScript code for it.

Drop a screenshot into the app, and the agent analyzes the layout, colors, spacing, and typography to produce a matching component using Tailwind CSS. You can preview the generated component right in the browser.

Built with [Agentspan](https://github.com/agentspan/agentspan).

## How it works

1. You upload a screenshot of a UI component
2. The image is sent to a visual LLM (GPT-5.5) through an Agentspan agent
3. The model analyzes the screenshot and generates a React + TypeScript component
4. The code appears in the browser, and you can click "Preview Component" to see it rendered

## Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- An OpenAI API key

### Install dependencies

**macOS / Linux:**
```bash
make setup
```

**Windows (or manually):**
```bash
pip install -r requirements.txt
cd preview
npm install
cd ..
```

### Set your API key

Grab your key from the [OpenAI API dashboard](https://platform.openai.com/api-keys), then:

**macOS / Linux:**
```bash
export OPENAI_API_KEY=your-key-here
```

**Windows:**
```bash
set OPENAI_API_KEY=your-key-here
```

### Start Agentspan

```bash
agentspan server start
```

This starts the Agentspan server at http://localhost:6767 where you can see traces of what your agent did.

### Run the app

```bash
python app.py
```

This starts the web app at http://localhost:8123 and automatically starts the preview server alongside it.

## Usage

1. Open http://localhost:8123
2. Drag and drop a screenshot (or click to upload)
3. Click "Generate Component"
4. View the generated code on the right
5. Click "Preview Component" to see it rendered in a new tab

## Project structure

```
component-forge/
├── app.py                 # FastAPI backend + agent definition
├── index.html             # Frontend UI
├── requirements.txt       # Python dependencies
└── preview/               # Vite + React app for live preview
    ├── src/
    │   ├── App.tsx         # Renders the generated component
    │   └── components/
    │       └── Generated.tsx  # Overwritten with generated code
    ├── vite.config.ts      # Vite config with preview API plugin
    └── package.json
```

## What works well

- **Simple components** (search bars, buttons, cards, badges) — near perfect results
- **Medium complexity** (navbars, pricing cards, form groups) — good structure, minor details off
- **Complex components** (dashboards, data tables, multi-tab UIs) — right structure, more details off

This is a single-shot agent by design. It generates the component in one pass without iterating. A future version could loop and re-prompt until the output matches the screenshot more closely.
