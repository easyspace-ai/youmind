const puppeteer = require('puppeteer');
(async () => {
    const browser = await puppeteer.launch({ args: ['--no-sandbox', '--disable-setuid-sandbox'] });
    const page = await browser.newPage();
    
    page.on('response', async (res) => {
        if (res.url().includes('/api/projects')) {
            console.log(`[NETWORK] ${res.request().method()} ${res.url()} -> ${res.status()}`);
            if (res.status() === 401) {
                console.log("ERR: UNAUTHORIZED");
            }
            try {
                let data = await res.json();
                console.log(`[NETWORK] Projects Returned: ${data.length || data.detail}`);
            } catch(e) {}
        }
    });

    await page.goto('http://127.0.0.1:40002/login', { waitUntil: 'networkidle0' });
    await page.type('input[type="text"]', 'root');
    await page.type('input[type="password"]', 'root');
    await page.click('button[type="submit"]');
    await page.waitForNavigation({ waitUntil: 'networkidle0' });
    
    await new Promise(r => setTimeout(r, 2000));
    await browser.close();
})();
