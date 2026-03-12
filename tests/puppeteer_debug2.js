const puppeteer = require('puppeteer');
(async () => {
    const browser = await puppeteer.launch({ 
        args: ['--no-sandbox', '--disable-setuid-sandbox'] 
    });
    const page = await browser.newPage();
    
    page.on('response', async (response) => {
        if (response.url().includes('/api/projects') && response.request().method() === 'GET') {
            console.log('--- FETCH PROJECTS API ---');
            console.log('Status', response.status());
            try {
               const json = await response.json();
               console.log('Items returned:', json.length || json);
            } catch(e){}
        }
    });

    console.log("Navigating to frontend...");
    await page.goto('http://127.0.0.1:40002/login', { waitUntil: 'networkidle0' });
    
    await page.type('input[type="text"]', 'root');
    await page.type('input[type="password"]', 'root');
    await page.click('button[type="submit"]');
    
    await page.waitForNavigation({ waitUntil: 'networkidle0' });
    console.log("Logged in, doing projects call");
    
    await page.goto('http://127.0.0.1:40002/boards', { waitUntil: 'networkidle0' });
    
    await new Promise(r => setTimeout(r, 2000));
    await browser.close();
})();
