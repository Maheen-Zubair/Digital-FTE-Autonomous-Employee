import http from 'http';
import { URL } from 'url';

const CLIENT_ID = process.env.LINKEDIN_CLIENT_ID || '';
const CLIENT_SECRET = process.env.LINKEDIN_CLIENT_SECRET || '';
const REDIRECT_URI = 'http://localhost:3000/callback';
const SCOPE = 'openid profile w_member_social';

// Step 1: Generate auth URL
const authUrl = `https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id=${CLIENT_ID}&redirect_uri=${encodeURIComponent(REDIRECT_URI)}&scope=${encodeURIComponent(SCOPE)}`;

console.log('\n=== LinkedIn OAuth Flow ===');
console.log('\nOpen this URL in your browser:\n');
console.log(authUrl);
console.log('\nWaiting for callback...\n');

// Step 2: Start local server to catch the callback
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost:3000');

  if (url.pathname === '/callback') {
    const code = url.searchParams.get('code');
    const error = url.searchParams.get('error');

    if (error) {
      console.error('Error:', error);
      res.end('Error: ' + error);
      server.close();
      return;
    }

    if (code) {
      console.log('Got authorization code. Exchanging for token...');

      // Step 3: Exchange code for access token
      try {
        const tokenRes = await fetch('https://www.linkedin.com/oauth/v2/accessToken', {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: new URLSearchParams({
            grant_type: 'authorization_code',
            code: code,
            redirect_uri: REDIRECT_URI,
            client_id: CLIENT_ID,
            client_secret: CLIENT_SECRET,
          }),
        });

        const data = await tokenRes.json();

        if (data.access_token) {
          console.log('\n=== SUCCESS ===');
          console.log('\nAccess Token:\n');
          console.log(data.access_token);
          console.log('\nExpires in:', data.expires_in, 'seconds');
          console.log('\nAdd this to your .env file as LINKEDIN_ACCESS_TOKEN');

          res.writeHead(200, { 'Content-Type': 'text/html' });
          res.end('<h1>Success!</h1><p>Access token generated. You can close this tab.</p>');
        } else {
          console.error('Token error:', JSON.stringify(data));
          res.end('Token error: ' + JSON.stringify(data));
        }
      } catch (err) {
        console.error('Fetch error:', err.message);
        res.end('Error: ' + err.message);
      }

      setTimeout(() => server.close(), 1000);
    }
  }
});

server.listen(3000, () => {
  console.log('Listening on http://localhost:3000/callback');
});
