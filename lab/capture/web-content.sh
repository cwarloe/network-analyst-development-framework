#!/bin/sh
# Harmless pages for the capture range's web host. No real data, no executables.
mkdir -p /srv/www/downloads /srv/www/updates
cat > /srv/www/index.html <<'HTML'
<!doctype html><title>Corp portal</title><h1>Corp portal</h1><p>Synthetic NADF training page.</p>
HTML
cat > /srv/www/news.html <<'HTML'
<!doctype html><title>News</title><p>Nothing to report. Synthetic NADF training page.</p>
HTML
printf '{"channel":"stable","version":"1.0.0","note":"synthetic NADF training data"}\n' > /srv/www/updates/manifest.json
printf 'NADF lab sample file. Harmless text for file-extraction practice.\nNADF-LAB-SAMPLE-0001\n' > /srv/www/downloads/nadf-lab-sample.txt
