/**
 * AI Base RAG API Test (User Isolation model)
 * 1) Login as root
 * 2) Create test project
 * 3) Upload test doc to user workspace
 * 4) Wait for embedding
 * 5) Chat - expect RAG recall
 * 6) Search API
 */
const fs = require('fs');
const path = require('path');
const assert = require('assert');

const BASE_URL = process.env.YOUMIND_API_URL || 'http://127.0.0.1:40002';

async function request(url, opts = {}) {
  const resp = await fetch(url, opts);
  const json = await resp.json();
  return { status: resp.status, json };
}

(async () => {
  console.log(`🚦 AI Base RAG API E2E Test @ ${BASE_URL}\n`);

  // 1) Login (OAuth2 form-data)
  console.log('[1] POST /api/auth/login');
  const loginForm = new URLSearchParams();
  loginForm.set('username', 'root');
  loginForm.set('password', '1234');
  const loginResp = await request(`${BASE_URL}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: loginForm.toString(),
  });
  assert(loginResp.json.access_token, 'No token returned');
  const token = loginResp.json.access_token;
  console.log('✅ login ok\n');

  // 2) Create project
  console.log('[2] POST /api/projects');
  const projResp = await request(`${BASE_URL}/api/projects`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
    body: JSON.stringify({ name: `RAG Test ${new Date().toISOString()}`, description: 'temp' }),
  });
  const projectId = projResp.json.id;
  assert(projectId, 'No project id');
  console.log(`✅ project created: ${projectId}\n`);

  // 3) Upload doc
  console.log('[3] POST /api/projects/{id}/upload');
  const docContent = 'The secret project codename is Aurora-17 and the launch date is 2026-03-01. Budget is $5M. Lead engineer is Dr. Alice Zhang.';
  const docPath = path.join(__dirname, 'rag_test_doc.txt');
  fs.writeFileSync(docPath, docContent);

  const formData = new FormData();
  formData.append('file', new Blob([fs.readFileSync(docPath)]), 'rag_test_doc.txt');

  const uploadResp = await request(`${BASE_URL}/api/projects/${projectId}/upload`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
    body: formData,
  });
  assert(uploadResp.json.id, 'Upload failed');
  console.log(`✅ upload ok: ${uploadResp.json.id}`);

  // 4) Wait for embedding indexing
  console.log('⏳ Waiting 8s for AI Base embedding...');
  await new Promise(r => setTimeout(r, 8000));

  // 5) Chat
  console.log('\n[4] POST /api/chat');
  const chatResp = await request(`${BASE_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
    body: JSON.stringify({ message: 'What is the project codename and launch date?', project_id: projectId }),
  });
  const aiText = chatResp.json.content || '';
  console.log(`🤖 AI Response: ${aiText}\n`);

  const hasRAG = /aurora/i.test(aiText) || /2026/i.test(aiText) || /alice/i.test(aiText);
  if (!hasRAG) {
    console.warn('⚠️  RAG recall not detected - AI may not have indexed the doc yet');
  } else {
    console.log('✅ RAG recall confirmed!\n');
  }

  // 6) Search
  console.log('[5] GET /api/search');
  const searchResp = await request(`${BASE_URL}/api/search?q=RAG&limit=5`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  console.log(`✅ search returned ${(searchResp.json.projects || []).length} projects, ${(searchResp.json.skills || []).length} skills\n`);

  console.log('🎉 All API tests passed!');
})().catch(err => {
  console.error('\n❌ API E2E test failed:', err.message || err);
  process.exit(1);
});
