const puppeteer = require('puppeteer');
(async () => {
    const browser = await puppeteer.launch({ 
        args: ['--no-sandbox', '--disable-setuid-sandbox'] 
    });
    const page = await browser.newPage();
    
    // Capture console logs
    page.on('console', msg => console.log('BROWSER_CONSOLE:', msg.type(), msg.text()));
    
    // Capture network errors
    page.on('requestfailed', request => {
        console.log('REQUEST_FAILED:', request.url(), request.failure().errorText);
    });
    
    page.on('response', response => {
        if (!response.ok()) {
            console.log('RESPONSE_ERROR:', response.url(), response.status());
        }
    });

    console.log("Navigating to frontend...");
    await page.goto('http://127.0.0.1:40002/login', { waitUntil: 'networkidle0' });
    
    // Force log in
    await page.type('input[type="text"]', 'root');
    await page.type('input[type="password"]', 'root');
    await page.click('button[type="submit"]');
    
    await page.waitForNavigation({ waitUntil: 'networkidle0' });
    console.log("Logged in, current URL:", page.url());
    
    // Go to boards
    await page.goto('http://127.0.0.1:40002/boards', { waitUntil: 'networkidle0' });
    
    // Wait for projects
    await new Promise(r => setTimeout(r, 2000));
    const body = await page.evaluate(() => document.body.innerHTML);
    if (body.includes('产品调研')) {
        console.log("PROJECTS FOUND IN DOM!");
    } else {
        console.log("PROJECTS NOT FOUND. DOM Snippet:");
        console.log("Empty state found?", body.includes('还没有项目'));
    }
    
    await browser.close();
})();
