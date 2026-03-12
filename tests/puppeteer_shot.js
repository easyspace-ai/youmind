const puppeteer = require('puppeteer');
(async () => {
    const browser = await puppeteer.launch({ 
        args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1280,800'] 
    });
    const page = await browser.newPage();
    await page.setViewport({ width: 1280, height: 800 });

    console.log("Navigating to login...");
    await page.goto('http://127.0.0.1:40002/login', { waitUntil: 'networkidle0' });
    
    await page.type('input[type="text"]', 'root');
    await page.type('input[type="password"]', 'root');
    await page.click('button[type="submit"]');
    
    await page.waitForNavigation({ waitUntil: 'networkidle0' });
    console.log("Logged in, going to boards");
    await page.goto('http://127.0.0.1:40002/boards', { waitUntil: 'networkidle0' });
    await new Promise(r => setTimeout(r, 2000));
    
    await page.screenshot({ path: '/root/.openclaw/workspace/youmind-project/tests/boards.png' });
    console.log("Screenshot taken: tests/boards.png");
    
    const count = await page.evaluate(() => {
        return document.querySelectorAll('main a[href^="/boards/"]').length;
    });
    console.log("Project links found in main content:", count);
    
    const sidebarCount = await page.evaluate(() => {
        return document.querySelectorAll('aside a[href^="/boards/"]').length;
    });
    console.log("Project links found in sidebar:", sidebarCount);

    await browser.close();
})();
