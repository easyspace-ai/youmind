#!/usr/bin/env bash
# Agent Browser Skill E2E Script (declarative guide)
# Goal: create project -> upload document -> ask chat question
# NOTE: This is a guided script. Run each step in a terminal where `agent-browser` is available.

set -e

BASE_URL=${YOUMIND_BASE_URL:-"http://127.0.0.1:40002"}

cat <<'INSTRUCTIONS'

==================== YouMind AI Base RAG E2E (Agent Browser Skill) ====================
Prerequisites:
- YouMind backend is running (default: http://127.0.0.1:40002)
- You can access the UI in a browser (if frontend is served separately, adjust URL)
- You have `agent-browser` CLI available

Optional: open in a visible browser tab if you want to watch the steps.

STEP 1) Open the app
---------------------------------------------------------------------------------------
agent-browser open "$BASE_URL"
# If the app is a separate frontend URL, change BASE_URL accordingly.

STEP 2) Login (root / 1234)
---------------------------------------------------------------------------------------
# Take a snapshot to get element refs
agent-browser snapshot
# Example (replace refs from snapshot output):
# agent-browser type @e12 "root"
# agent-browser type @e13 "1234"
# agent-browser click @e14   # Login button

STEP 3) Create a new project
---------------------------------------------------------------------------------------
agent-browser snapshot
# Example (replace refs from snapshot output):
# agent-browser click @e21   # "新建项目" or "+" button
# agent-browser type @e22 "RAG E2E Project"
# agent-browser click @e23   # Confirm create

STEP 4) Upload document
---------------------------------------------------------------------------------------
# Prepare a local document
cat > /tmp/rag_e2e_doc.txt <<'DOC'
YouMind RAG E2E Doc
Key Fact: The project codename is "Aurora-17" and launch window is "2026-03-01".
DOC

agent-browser snapshot
# Example (replace refs from snapshot output):
# agent-browser click @e31   # "上传文档" button
# agent-browser upload @e32 /tmp/rag_e2e_doc.txt
# agent-browser click @e33   # Confirm upload

STEP 5) Chat with RAG question
---------------------------------------------------------------------------------------
agent-browser snapshot
# Example (replace refs from snapshot output):
# agent-browser type @e41 "What is the project codename and launch window?"
# agent-browser click @e42   # Send button
# agent-browser wait 2000
# agent-browser snapshot
# Verify response contains "Aurora-17" or "2026-03-01" in the assistant message.

=======================================================================================
Tips:
- Replace @eXX with actual element refs from the latest snapshot.
- If the UI uses dynamic rendering, add wait between steps: agent-browser wait 1000

INSTRUCTIONS
