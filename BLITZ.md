# Deploy on blitz.cloud
1. Upload all files of this folder to the root of a GitHub repo.
2. dashboard.blitz.cloud -> Host something new -> pick the GitHub repo (it builds the Dockerfile).
3. Port: 8080.
4. Environment variable: PUBLIC_DOMAIN = your blitz address (without https://), e.g. emad.yourname.prod.page
5. If blitz offers a persistent volume/storage, mount it at /var/lib/pasarguard (otherwise users are lost on restart).
6. Use an always-on plan (free plan sleeps after 30 min -> unstable ping).
7. Open the address, wait for 100%, enter the panel. Use xhttp / ws configs over TLS 443 (Reality/raw TCP won't work).
