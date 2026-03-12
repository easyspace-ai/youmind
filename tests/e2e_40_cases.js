const assert = require('assert');

const BASE_URL = 'http://127.0.0.1:40001/api';
let token = '';

class HttpClient {
  static async request(endpoint, options = {}) {
    const url = `${BASE_URL}${endpoint}`;
    const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const config = { ...options, headers };
    if (config.body && typeof config.body !== 'string') {
        config.body = JSON.stringify(config.body);
    }
    
    // console.log(`\n=> [${config.method || 'GET'}] ${url}`);
    
    const res = await fetch(url, config);
    
    let data;
    try { data = await res.json(); } catch(e) { data = await res.text(); }
    
    if (!res.ok) {
        throw new Error(`API Error [${res.status}]: ${JSON.stringify(data)}`);
    }
    return data;
  }
  
  static get(endpoint) { return this.request(endpoint); }
  static post(endpoint, body) { return this.request(endpoint, { method: 'POST', body }); }
  static patch(endpoint, body) { return this.request(endpoint, { method: 'PATCH', body }); }
  static put(endpoint, body) { return this.request(endpoint, { method: 'PUT', body }); }
  static del(endpoint) { return this.request(endpoint, { method: 'DELETE' }); }
}

async function runTests() {
  console.log("🚀 Starting E2E API Tests...");
  let pass = 0, fail = 0;
  
  const testId = Date.now().toString().slice(-6);
  let userId, projectId, skillId, messageId, resourceId;

  const cases = [
    // === AUTH ===
    {
      name: "[1] Register new user",
      run: async () => {
        const body = { username: `testuser_${testId}`, email: `test_${testId}@example.com`, password: "password123" };
        const data = await HttpClient.post('/auth/register', body);
        assert.ok(data.id, 'Missing user ID');
        assert.equal(data.username, body.username);
        userId = data.id;
      }
    },
    {
      name: "[2] Prevent duplicate registration",
      run: async () => {
        const body = { username: `testuser_${testId}`, email: `test_${testId}@example.com`, password: "password123" };
        await assert.rejects(
            HttpClient.post('/auth/register', body),
            /API Error \[400\]/
        );
      }
    },
    {
      name: "[3] Login existing user",
      run: async () => {
        const body = new URLSearchParams();
        body.append('username', `testuser_${testId}`);
        body.append('password', 'password123');
        const res = await fetch(`${BASE_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: body.toString()
        });
        const data = await res.json();
        assert.ok(data.access_token, "Missing access_token");
        token = data.access_token;
      }
    },
    {
      name: "[4] Get Current User Profile (/me)",
      run: async () => {
        const data = await HttpClient.get('/auth/me');
        assert.equal(data.username, `testuser_${testId}`);
      }
    },
    {
      name: "[5] Update Current User Profile",
      run: async () => {
        const data = await HttpClient.patch('/auth/me', { username: `updated_${testId}` });
        assert.equal(data.username, `updated_${testId}`);
      }
    },

    // === PROJECTS ===
    {
      name: "[6] Create an empty project",
      run: async () => {
        const data = await HttpClient.post('/projects', { name: `Project_${testId}`, description: "Test Description" });
        assert.ok(data.id);
        projectId = data.id;
      }
    },
    {
      name: "[7] Read the created project",
      run: async () => {
        const data = await HttpClient.get(`/projects/${projectId}`);
        assert.equal(data.name, `Project_${testId}`);
      }
    },
    {
      name: "[8] Update project name & description",
      run: async () => {
        const data = await HttpClient.patch(`/projects/${projectId}`, { name: `Project_${testId}_V2` });
        assert.equal(data.name, `Project_${testId}_V2`);
      }
    },
    {
      name: "[9] List projects includes newly created",
      run: async () => {
        const data = await HttpClient.get('/projects');
        assert.ok(Array.isArray(data), "Projects should be array");
        assert.ok(data.find(p => p.id === projectId), "Project should exist in list");
      }
    },
    {
      name: "[10] Archive a project",
      run: async () => {
        const data = await HttpClient.patch(`/projects/${projectId}`, { status: "archived" });
        assert.equal(data.status, "archived");
      }
    },
    {
      name: "[11] Query archived projects explicitly",
      run: async () => {
        const data = await HttpClient.get('/projects?status=archived');
        assert.ok(data.find(p => p.id === projectId), "Archived project should show up in filtered query");
      }
    },
    {
      name: "[12] Restore archived project to active",
      run: async () => {
        const data = await HttpClient.patch(`/projects/${projectId}`, { status: "active" });
        assert.equal(data.status, "active");
      }
    },
    
    // === SKILLS ===
    {
      name: "[13] List all available skills",
      run: async () => {
        const data = await HttpClient.get('/skills');
        assert.ok(Array.isArray(data));
      }
    },
    {
      name: "[14] Get recommended skills",
      run: async () => {
        const data = await HttpClient.get('/skills/recommended');
        assert.ok(Array.isArray(data));
      }
    },
    {
      name: "[15] Create personal custom skill",
      run: async () => {
        const payload = { name: `CustomSkill_${testId}`, category: "write", description: "My custom write prompt" };
        const data = await HttpClient.post('/skills', payload);
        assert.equal(data.name, payload.name);
        skillId = data.id;
      }
    },
    {
      name: "[16] Retrieve custom skill details",
      run: async () => {
        const data = await HttpClient.get(`/skills/${skillId}`);
        assert.equal(data.id, skillId);
      }
    },
    {
      name: "[17] Update existing skill details",
      run: async () => {
        const data = await HttpClient.patch(`/skills/${skillId}`, { description: "Updated desc" });
        assert.equal(data.description, "Updated desc");
      }
    },
    {
      name: "[18] Query skills by category",
      run: async () => {
        const data = await HttpClient.get('/skills?category=write');
        assert.ok(data.every(s => s.category === 'write'), "All returned skills should be category 'write'");
      }
    },
    {
      name: "[19] Install a skill for the user",
      run: async () => {
        const data = await HttpClient.post(`/skills/${skillId}/install`);
        assert.ok(data.message.includes("installed"));
      }
    },
    {
      name: "[20] List installed skills to verify installation",
      run: async () => {
        const data = await HttpClient.get('/skills/installed');
        assert.ok(data.find(s => s.id === skillId), "Skill should be in installed list");
      }
    },
    {
      name: "[21] Search skills by name query",
      run: async () => {
        const data = await HttpClient.get(`/skills?search=CustomSkill_${testId}`);
        assert.equal(data[0].id, skillId);
      }
    },
    
    // === CHAT & MESSAGES ===
    {
      name: "[22] List empty messages for new project",
      run: async () => {
        const data = await HttpClient.get(`/projects/${projectId}/messages`);
        assert.equal(data.length, 0);
      }
    },
    {
      name: "[23] Create User manual message in project",
      run: async () => {
        const msg = { content: "Hello test", skill_id: null, attachments: {} };
        const data = await HttpClient.post(`/projects/${projectId}/messages`, msg);
        assert.equal(data.content, "Hello test");
        messageId = data.id;
      }
    },
    {
      name: "[24] List messages confirms user message exists",
      run: async () => {
        const data = await HttpClient.get(`/projects/${projectId}/messages`);
        assert.equal(data.length, 1);
        assert.equal(data[0].id, messageId);
      }
    },
    {
      name: "[25] Invoke AI Chat (non-streaming) endpoint",
      run: async () => {
        // Warning: This explicitly calls actual AI if there's no mock! 
        // Assuming test configuration handles it gracefully or it completes fast
        const payload = {
            message: "Just say 'pong' exactly",
            project_id: projectId
        };
        const data = await HttpClient.post(`/chat`, payload);
        assert.ok(data.content, "Should return AI response");
        assert.equal(data.role, "assistant");
      }
    },
    {
      name: "[26] AI Chat response is automatically persisted in project messages",
      run: async () => {
        const data = await HttpClient.get(`/projects/${projectId}/messages`);
        assert.equal(data.length, 3); // Initial user + User query 'pong' + AI Response
      }
    },
    {
      name: "[27] Invoke AI Chat with explicit Skill ID applied",
      run: async () => {
        const payload = {
            message: "Test with skill",
            project_id: projectId,
            skill_id: skillId
        };
        const data = await HttpClient.post(`/chat`, payload);
        assert.equal(data.skill_id, skillId, "Response should tag the skill used");
      }
    },
    {
      name: "[28] Create Chat without ProjectID generates new Project wrapper",
      run: async () => {
        const payload = { message: "Orphaned message" };
        const data = await HttpClient.post(`/chat`, payload);
        assert.ok(data.project_id, "Platform should autobuild a project");
        assert.notEqual(data.project_id, projectId);
      }
    },

    // === RESOURCES ===
    {
      name: "[29] Fetch empty resources for new project",
      run: async () => {
        const data = await HttpClient.get(`/projects/${projectId}/resources`);
        assert.equal(data.length, 0);
      }
    },
    {
      name: "[30] Create an Output Resource inside project",
      run: async () => {
        const payload = { type: "output", name: "Generated Doc", content: "# Hello" };
        const data = await HttpClient.post(`/projects/${projectId}/resources`, payload);
        assert.equal(data.type, "output");
        resourceId = data.id;
      }
    },
    {
      name: "[31] Create a Link Resource inside project",
      run: async () => {
        const payload = { type: "link", name: "Google", url: "https://google.com" };
        const data = await HttpClient.post(`/projects/${projectId}/resources`, payload);
        assert.equal(data.type, "link");
      }
    },
    {
      name: "[32] Get mixed resources list verifies multiple types exist",
      run: async () => {
        const data = await HttpClient.get(`/projects/${projectId}/resources`);
        assert.ok(data.length >= 2);
      }
    },
    {
      name: "[33] Query resources specifically by 'output' type",
      run: async () => {
        const data = await HttpClient.get(`/projects/${projectId}/resources?resource_type=output`);
        assert.ok(data.every(r => r.type === 'output'));
        assert.equal(data[0].id, resourceId);
      }
    },
    {
      name: "[34] Query resources specifically by 'link' type",
      run: async () => {
        const data = await HttpClient.get(`/projects/${projectId}/resources?resource_type=link`);
        assert.ok(data.every(r => r.type === 'link'));
      }
    },
    {
      name: "[35] Delete an output resource from project",
      run: async () => {
        const data = await HttpClient.del(`/projects/${projectId}/resources/${resourceId}`);
        assert.ok(data.message);
      }
    },
    {
      name: "[36] Resource list should no longer contain the deleted output",
      run: async () => {
        const data = await HttpClient.get(`/projects/${projectId}/resources?resource_type=output`);
        assert.equal(data.length, 0);
      }
    },

    // === DELETIONS / CLEANUP (VERIFIES CASCADES) ===
    {
      name: "[37] Uninstall custom skill",
      run: async () => {
        const data = await HttpClient.post(`/skills/${skillId}/uninstall`);
        assert.ok(data.message.includes("uninstalled"));
      }
    },
    {
      name: "[38] Installed skills list should no longer show skill",
      run: async () => {
        const data = await HttpClient.get('/skills/installed');
        assert.ok(!data.find(s => s.id === skillId));
      }
    },
    {
      name: "[39] Delete Custom Skill",
      run: async () => {
        const data = await HttpClient.del(`/skills/${skillId}`);
        assert.ok(data.message);
      }
    },
    {
      name: "[40] Delete created project",
      run: async () => {
        const data = await HttpClient.del(`/projects/${projectId}`);
        assert.ok(data.message);
      }
    },
    {
      name: "[41] Verifying project cascade delete (try fetching project)",
      run: async () => {
         await assert.rejects(
             HttpClient.get(`/projects/${projectId}`),
             /API Error \[404\]/
         );
      }
    },
    {
      name: "[42] Model catalog endpoint availability",
      run: async () => {
        const data = await HttpClient.get(`/models`);
        assert.ok(data.models);
        assert.ok(data.default_model);
      }
    }
  ];

  for (const c of cases) {
    try {
      await c.run();
      console.log(`✅ ${c.name}`);
      pass++;
    } catch (e) {
      console.log(`❌ ${c.name}`);
      console.error(`   ${e.message}`);
      fail++;
    }
  }

  console.log(`\n==========================================`);
  console.log(`Test Suite Finished: ${pass} Passed | ${fail} Failed`);
  if (fail > 0) process.exit(1);
}

runTests();
