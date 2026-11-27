# CareSource Copilot Studio to GitHub Copilot MCP Bridge

Connect your Microsoft Copilot Studio agent to GitHub Copilot Chat in VS Code using Direct Line and the Model Context Protocol (MCP).

---

## Architecture Overview

```
VS Code (GitHub Copilot Chat)
          │
          │ (stdio / MCP Tool Call)
          ▼
Python MCP Server (mcp_server.py)
          │
          │ (REST API / Direct Line v3)
          ▼
Microsoft Direct Line Gateway
          │
          ▼
CareSource Copilot Studio Agent
```

---

## Project Structure

```
Copilot Studio/
├── .vscode/
│   └── mcp.json             # VS Code MCP server registration
├── config.py                # Environment configuration loader
├── direct_line.py           # Direct Line API communication handler
├── mcp_server.py            # FastMCP server exposing invoke_copilot_agent tool
├── test_direct_line.py      # Diagnostic CLI test script
├── requirements.txt         # Dependencies (mcp, httpx, python-dotenv)
├── .env                     # Local secrets (ignored by Git)
├── .env.example             # Template for .env
└── README.md
```

---

## Getting Started

### 1. Set Up Python Virtual Environment
In your terminal, navigate to this project folder:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Your Direct Line Secret
1. In Microsoft Copilot Studio, navigate to:
   **Settings → Security → Web channel security**
2. Copy **Secret 1** (or Secret 2).
3. Open [.env](.env) in this workspace and paste your key:
   ```env
   DIRECT_LINE_SECRET=your_actual_direct_line_secret_here
   DIRECT_LINE_BASE_URL=https://directline.botframework.com
   ```

### 3. Verify Direct Line Connection (CLI Test)
Before launching MCP in VS Code, run the diagnostic test script:
```powershell
python test_direct_line.py
```
If successful, you will see:
- Token generation confirmation
- Conversation session ID
- A live response from your CareSource agent

---

## 4. Using in VS Code GitHub Copilot Chat

1. Open the Command Palette in VS Code (`Ctrl + Shift + P`).
2. Type `MCP: List Servers` or open the MCP view.
3. Verify that `caresource-agent` is registered and running.
4. Open **GitHub Copilot Chat** in VS Code and switch to **Agent Mode**.
5. Prompt Copilot:
   > *"Ask the CareSource agent: What are your capabilities?"*
   >
   > *"Can you explain your first capability with an example?"* (maintains conversation context)
