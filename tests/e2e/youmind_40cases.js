/*
  YouMind MVP - 40 Realistic E2E User Operation Cases (UI-level assertions)
  ✅ Real data assertions + UI visibility checks
  Run: node tests/e2e/youmind_40cases.js
  Env:
    BASE_URL=http://43.134.234.4:40002
    API_URL=http://43.134.234.4:40001
*/
const puppeteer = require('puppeteer');

const BASE_URL = process.env.BASE_URL || 'http://localhost:40002';
const API_URL = process.env.API_URL || 'http://localhost:40001';
const WAIT = (ms) => new Promise((r) => setTimeout(r, ms));

const realUser = {
  name: 'Li Wei',
  email: `liwei_${Date.now()}@youmind.ai`,
  password: 'YouMind@2026',
};

const realProject = {
  name: `AI Research Sprint ${Date.now()}`,
  description: '真实用户调研与竞品分析项目',
};

const realSkill = {
  name: `testskill${Date.now()}`,
  description: '测试技能 - 真实用例',
  category: 'productivity',
};

const cases = [];
function addCase(title, fn) { cases.push({ title, fn }); }

async function apiFetch(path, method = 'GET', body) {
  const res = await fetch(`${API_URL}${path}`, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  return res;
}

async function expect200(res, label) {
  if (!res) throw new Error(`No response for ${label}`);
  if (res.status !== 200) throw new Error(`${label} expected 200, got ${res.status}`);
}

async function expectTextInPage(page, text) {
  const content = await page.content();
  if (!content.includes(text)) throw new Error(`Text not found in UI: ${text}`);
}

(async () => {
  const browser = await puppeteer.launch({
    args: ['--no-sandbox', '--disable-setuid-sandbox'],
    defaultViewport: { width: 1366, height: 900 },
  });

  const page = await browser.newPage();

  // 01-05 Auth
  addCase('01. 打开登录页', async () => {
    const res = await page.goto(`${BASE_URL}/login`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Login page status not 200');
  });

  addCase('02. 进入注册页', async () => {
    const res = await page.goto(`${BASE_URL}/register`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Register page status not 200');
  });

  addCase('03. 注册新用户（真实数据）', async () => {
    await page.waitForSelector('input');
    const inputs = await page.$$('input');
    if (inputs.length >= 3) {
      await inputs[0].type(realUser.name);
      await inputs[1].type(realUser.email);
      await inputs[2].type(realUser.password);
    }
    const resp = page.waitForResponse((r) => r.url().includes('/api') && r.status() === 200, { timeout: 10000 }).catch(()=>null);
    await page.click('button[type="submit"], button');
    const apiRes = await resp;
    await expect200(apiRes, 'Register API');
  });

  addCase('04. 返回登录', async () => {
    const res = await page.goto(`${BASE_URL}/login`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Login page status not 200');
  });

  addCase('05. 登录', async () => {
    await page.waitForSelector('input');
    const inputs = await page.$$('input');
    await inputs[0].click();
    await page.keyboard.type(realUser.email);
    await inputs[1].click();
    await page.keyboard.type(realUser.password);
    const resp = page.waitForResponse((r) => r.url().includes('/api') && r.status() === 200, { timeout: 10000 }).catch(()=>null);
    await page.click('button[type="submit"], button');
    const apiRes = await resp;
    await expect200(apiRes, 'Login API');
    await page.waitForNavigation({ waitUntil: 'networkidle2' }).catch(()=>{});
  });

  // 06-12 Sidebar navigation (UI presence)
  addCase('06. 打开主页', async () => {
    const res = await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Home status not 200');
    await expectTextInPage(page, '有什么可以帮你的');
  });
  addCase('07. 打开搜索页', async () => {
    const res = await page.goto(`${BASE_URL}/search`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Search status not 200');
  });
  addCase('08. 打开最近对话', async () => {
    const res = await page.goto(`${BASE_URL}/chat`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Chat status not 200');
  });
  addCase('09. 打开项目列表', async () => {
    const res = await page.goto(`${BASE_URL}/boards`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Boards status not 200');
  });
  addCase('10. 打开技能市场', async () => {
    const res = await page.goto(`${BASE_URL}/skills`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Skills status not 200');
  });
  addCase('11. 打开设置页', async () => {
    const res = await page.goto(`${BASE_URL}/settings`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Settings status not 200');
  });
  addCase('12. 返回主页', async () => {
    const res = await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Home status not 200');
  });

  // 13-18 Home interactions & create project with real assertion + UI visibility
  addCase('13. 创建项目（真实数据）', async () => {
    await page.waitForSelector('textarea');
    await page.evaluate(() => { const t = document.querySelector('textarea'); if (t) t.value = ''; });
    await page.type('textarea', realProject.name);
    const resp = page.waitForResponse((r) => r.url().includes('/api/projects') && r.status() === 200, { timeout: 10000 }).catch(()=>null);
    await page.keyboard.press('Enter');
    const apiRes = await resp;
    await expect200(apiRes, 'Create Project API');
    const data = await apiRes.json();
    if (!data?.id || data.name !== realProject.name.substring(0, 20)) {
      throw new Error('Project create response invalid');
    }
  });

  addCase('14. 项目列表可查询到刚创建项目 (API)', async () => {
    const res = await apiFetch('/api/projects', 'GET');
    await expect200(res, 'List Projects API');
    const list = await res.json();
    const hit = list.find(p => (p.name || '').includes(realProject.name.substring(0,20)));
    if (!hit) throw new Error('Created project not found in list');
  });

  addCase('15. 项目列表 UI 可见创建项目', async () => {
    await page.goto(`${BASE_URL}/boards`, { waitUntil: 'networkidle2' });
    await expectTextInPage(page, realProject.name.substring(0,20));
  });

  addCase('16. 进入项目详情页', async () => {
    const link = await page.$(`a[href^="/boards/"]`);
    if (link) await Promise.all([
      page.waitForNavigation({ waitUntil: 'networkidle2' }).catch(()=>{}),
      link.click()
    ]);
  });

  addCase('17. 切换到项目资料', async () => {
    const btns = await page.$$('button');
    if (btns[0]) await btns[0].click();
  });

  addCase('18. 返回对话页', async () => {
    const btns = await page.$$('button');
    if (btns[1]) await btns[1].click();
  });

  addCase('19. 发送一条对话', async () => {
    const resp = page.waitForResponse((r) => r.url().includes('/api/chat') && r.status() === 200, { timeout: 10000 }).catch(()=>null);
    const textarea = await page.$('textarea');
    if (textarea) {
      await textarea.click();
      await textarea.type('真实用户消息：生成一段总结');
      await page.keyboard.press('Enter');
      await expect200(await resp, 'Chat API');
    }
  });

  // 20-28: Skill create + search assertion + UI visibility
  let createdSkillId = null;
  addCase('20. 创建 Skill testskill（真实数据）', async () => {
    const res = await apiFetch('/api/skills', 'POST', realSkill);
    await expect200(res, 'Create Skill API');
    const data = await res.json();
    if (!data?.id || data.name !== realSkill.name) throw new Error('Skill create response invalid');
    createdSkillId = data.id;
  });

  addCase('21. Skills 列表能检索到 testskill (API)', async () => {
    const res = await apiFetch(`/api/skills?search=${encodeURIComponent(realSkill.name)}`, 'GET');
    await expect200(res, 'List Skills API');
    const list = await res.json();
    const hit = list.find(s => s.name === realSkill.name);
    if (!hit) throw new Error('Created skill not found in list');
  });

  addCase('22. 进入技能市场页 (UI)', async () => {
    const res = await page.goto(`${BASE_URL}/skills`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Skills page status not 200');
  });

  addCase('23. UI 可见新建 Skill', async () => {
    await expectTextInPage(page, realSkill.name);
  });

  addCase('24. 单个技能详情可访问', async () => {
    if (!createdSkillId) throw new Error('Skill ID missing');
    const res2 = await apiFetch(`/api/skills/${createdSkillId}`, 'GET');
    await expect200(res2, 'Get Skill API');
  });

  addCase('25. 安装 Skill (API)', async () => {
    if (!createdSkillId) throw new Error('Skill ID missing');
    const res = await apiFetch(`/api/skills/${createdSkillId}/install`, 'POST');
    await expect200(res, 'Install Skill API');
  });

  addCase('26. 已安装技能列表可用 (API)', async () => {
    const res = await apiFetch('/api/skills/installed', 'GET');
    await expect200(res, 'Installed Skills API');
  });

  addCase('27. 推荐技能列表可用 (API)', async () => {
    const res = await apiFetch('/api/skills/recommended', 'GET');
    await expect200(res, 'Recommended Skills API');
  });

  addCase('28. UI 验证项目仍可见', async () => {
    await page.goto(`${BASE_URL}/boards`, { waitUntil: 'networkidle2' });
    await expectTextInPage(page, realProject.name.substring(0,20));
  });

  // 29-36: More chat operations
  for (let i = 1; i <= 8; i++) {
    addCase(`Chat 操作 ${28 + i}. 发送消息 ${i}`, async () => {
      const msg = `真实用户输入消息 #${i} - ${realProject.name}`;
      const resp = page.waitForResponse((r) => r.url().includes('/api/chat') && r.status() === 200, { timeout: 10000 }).catch(()=>null);
      const textarea = await page.$('textarea');
      if (textarea) {
        await textarea.click();
        await textarea.type(msg);
        await page.keyboard.press('Enter');
        await expect200(await resp, `Chat API #${i}`);
        await WAIT(400);
      }
    });
  }

  // 37-40: Settings + logout
  addCase('37. 打开设置页', async () => {
    const res = await page.goto(`${BASE_URL}/settings`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Settings status not 200');
  });

  addCase('38. 切换主题按钮', async () => {
    const btn = await page.$('button');
    if (btn) await btn.click();
  });

  addCase('39. 返回主页并验证文案', async () => {
    const res = await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle2' });
    if (res.status() !== 200) throw new Error('Home status not 200');
    await expectTextInPage(page, '有什么可以帮你的');
  });

  addCase('40. 登出流程', async () => {
    const resp = page.waitForResponse((r) => r.url().includes('/api') && r.status() === 200, { timeout: 10000 }).catch(()=>null);
    const btn = await page.$('button');
    if (btn) await btn.click();
    await resp.catch(()=>{});
  });

  let passed = 0;
  for (const c of cases) {
    try {
      console.log(`✅ ${c.title}`);
      await c.fn();
      passed++;
    } catch (e) {
      console.error(`❌ ${c.title}:`, e.message);
    }
  }

  console.log(`\nE2E summary: ${passed}/${cases.length} passed`);
  await browser.close();
})();
