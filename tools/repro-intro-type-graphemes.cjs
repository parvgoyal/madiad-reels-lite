// Capture a matching time in each real Reels Lite composition, not a mock.
const path = require('node:path');
const fs = require('node:fs');
const {pathToFileURL} = require('node:url');
const puppeteer = require(path.resolve('hieu-ung/may/node_modules/puppeteer-core'));

(async () => {
  const browserPath = process.env.HYPERFRAMES_BROWSER_PATH ||
    fs.readFileSync('lam-viec/trinh-duyet.txt', 'utf8').trim();
  const browserArgs = process.env.REELS_REPRO_CHROMIUM_ARGS ?
    JSON.parse(process.env.REELS_REPRO_CHROMIUM_ARGS) : ['--allow-file-access-from-files'];
  const browser = await puppeteer.launch({
    executablePath: browserPath, args: browserArgs, headless: true,
    defaultViewport: { width: 1080, height: 1920, deviceScaleFactor: 1 }
  });
  try {
    for (const name of process.argv.slice(2)) {
      const directory = path.resolve('lam-viec/grapheme-evidence', name);
      const page = await browser.newPage();
      const errors = [];
      page.on('pageerror', error => errors.push(String(error)));
      await page.goto(pathToFileURL(path.join(directory, 'index.html')).href, {waitUntil: 'load'});
      const info = await page.evaluate(async () => {
        const time = 1.9;
        await document.fonts.ready;
        const videos = [...document.querySelectorAll('video')];
        for (const video of videos) {
          if (video.readyState < 1) throw Error('Source video could not be decoded');
          if (Math.abs(video.currentTime - time) > 0.001) {
            await new Promise((resolve, reject) => {
              video.addEventListener('seeked', resolve, {once: true});
              video.addEventListener('error', reject, {once: true});
              video.currentTime = time;
            });
          }
        }
        window.__timelines.main.seek(time, false).pause();
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        return {
          time, videoTimes: videos.map(video => video.currentTime),
          graphemes: [...document.querySelectorAll('.mg-ty-c')].map(el => el.textContent),
        };
      });
      if (errors.length) throw Error(errors.join('\n'));
      if (info.videoTimes.some(time => Math.abs(time - info.time) > 0.001))
        throw Error('Source video time mismatch');
      await page.screenshot({path: directory + '.png'});
      fs.writeFileSync(directory + '.json', JSON.stringify(info, null, 2) + '\n');
      console.log(name, JSON.stringify(info));
      await page.close();
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exit(1); });
