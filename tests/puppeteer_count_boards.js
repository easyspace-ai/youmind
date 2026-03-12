const puppeteer = require('puppeteer');
(async () => {
    const browser = await puppeteer.launch({ 
        args: ['--no-sandbox', '--disable-setuid-sandbox'] 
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
    
    const projectCards = await page.evaluate(() => {
        // Find links in main content that point to /boards/
        return Array.from(document.querySelectorAll('main a[href^="/boards/"]')).map(el => {
            const h3 = el.querySelector('h3');
            return h3 ? h3.innerText : 'Unknown';
        });
    });
    
    console.log("Cards rendered in main content:", projectCards.length);
    console.log("Names:", projectCards);

    await browser.close();
})();
