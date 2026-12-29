// Hindi signs with correct letter shaping (Blender's text object does not join Devanagari letters).  node make_signs.js
const { chromium } = require('playwright'), path = require('path');
const S = { ticket: 'टिकट', trust: 'नूर जन ट्रस्ट', note: 'केसरिया के<br>पीछे वाली सीट<br>मुफ़्त', operator: 'ऑपरेटर', talkies: 'नूर टॉकीज़' };
(async () => { const b = await chromium.launch(), p = await b.newPage({ deviceScaleFactor: 2 });
  for (const [k, t] of Object.entries(S)) { await p.setContent(`<body style="margin:0;background:transparent"><div id=a style="display:inline-block;padding:14px 24px;font:700 150px/1.35 'Noto Sans Devanagari','Mukta','Lohit Devanagari',FreeSans;color:#fff;text-align:center;white-space:nowrap">${t}</div>`); await (await p.$('#a')).screenshot({ path: path.join(__dirname, k + '.png'), omitBackground: true }); }
  await b.close(); })();
