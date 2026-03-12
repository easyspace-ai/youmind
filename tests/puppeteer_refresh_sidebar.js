const puppeteer = require('puppeteer');
(async () => {
    const browser = await puppeteer.launch({ 
        args: ['--no-sandbox', '--disable-setuid-sandbox'] 
    });
    const page = await browser.newPage();
    
    await page.goto('http://127.0.0.1:40002/login', { waitUntil: 'networkidle0' });
    await page.type('input[type="text"]', 'root');
    await page.type('input[type="password"]', 'root');
    await page.click('button[type="submit"]');
    await page.waitForNavigation({ waitUntil: 'networkidle0' });
    
    // Go to a specific board to simulate detail page refresh
    await page.goto('http://127.0.0.1:40002/', { waitUntil: 'networkidle0' });
    await new Promise(r => setTimeout(r, 2000));
    
    const sidebarNames = await page.evaluate(() => {
        const links = Array.from(document.querySelectorAll('aside a[href^="/boards/"]'));
        return links.map(el => el.innerText.trim()).filter(t => t && t !== '新建项目');
    });
    console.log("Sidebar projects found:", sidebarNames);
    
    await browser.close();
})();
