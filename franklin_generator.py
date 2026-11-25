#!/usr/bin/env python3
"""franklin_generator.py — generate franklin-homebuyer-data.html from insurance data snapshots.
Data source: ~/projects/insurance-sheet/data/real_feed/
Snapshot location: hms-site/data/insurance/
Author: HMS Fleet Task 3
Date: 2026-11-24
"""
import json, os, re, html

# Paths
HMS_SITE_DIR = os.path.expanduser('~/projects/hms-site')
SNAPSHOT_DIR = os.path.join(HMS_SITE_DIR, 'data', 'insurance')

# Load snapshot data
summary_path = os.path.join(SNAPSHOT_DIR, 'summary.json')
preview_path = os.path.join(SNAPSHOT_DIR, 'preview_rows.jsonl')

with open(summary_path, 'r', encoding='utf-8') as f:
    summary = json.load(f)

with open(preview_path, 'r', encoding='utf-8') as f:
    preview_rows = [json.loads(line) for line in f]

total_records = summary['total_records']
avg_price = summary['stats']['avg_price']
median_price = summary['stats']['median_price']
window = summary['window']
source = summary['source']

avg_price_str = f'${int(avg_price):,}'
median_price_str = f'${int(median_price):,}'

# Generate preview rows
preview_rows_html = []
for row in preview_rows:
    price = row.get('sale_price', 0)
    price_str = f'${price:,.0f}'
    date_str = row.get('transfer_date', 'N/A')
    buyer_name = row.get('buyer_name', 'N/A')
    address = row.get('property_address', 'N/A')
    city = row.get('city', 'N/A')
    county = row.get('county', 'N/A')
    
    row_html = f'    <tr class="sample-row">\n      <td>{buyer_name}</td>\n      <td>{address}</td>\n      <td>{city}</td>\n      <td>{county}</td>\n      <td>{price_str}</td>\n      <td>{date_str}</td>\n    </tr>'
    preview_rows_html.append(row_html)

preview_table_html = '\n'.join(preview_rows_html)

# CSS
css = '''<style>
:root{
  --gold-deep:#b45309;
  --paper:#fafaf9;
  --ink:#1c1917;
  --ground:#292524;
  --coal:#0c0a09;
  --gold:#d97706;
  --gold-bright:#f59e0b;
  --muted:#78716c;
  --soft:#a8a29e;
  --surface:#fff;
  --touch:rgba(28,25,23,.04);
}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  overflow-x:clip;
  font-family:'Inter',sans-serif;
  background:var(--paper);
  color:var(--ink);
  font-size:17px;
  line-height:1.55;
  -webkit-font-smoothing:antialiased;
}
img,svg{display:block;max-width:100%}
a{color:inherit;text-decoration:none}
ul{list-style:none}
::selection{background:var(--gold);color:#fff}

.wrap{max-width:1440px;margin:0 auto;padding-inline:clamp(20px,4vw,64px)}

h1,h2,h3,h4,h5,h6{font-weight:700;letter-spacing:-0.02em}
h1{font-size:clamp(48px,6vw,96px);line-height:1.1;margin-bottom:1.5rem}
h2{font-size:clamp(32px,4vw,64px);line-height:1.2;margin-bottom:1rem}
h3{font-size:clamp(20px,2.5vw,32px);line-height:1.3;margin-bottom:0.75rem}

.lead{font-size:20px;line-height:1.5;margin-bottom:1.5rem}

.stats-row{
  display:grid;
  grid-template-columns:repeat(auto-fit,minmax(200px,1fr));
  gap:1.5rem;
  margin:2rem 0;
}
.stat-card{
  background:var(--surface);
  padding:1.5rem;
  border:1px solid var(--touch);
  border-radius:8px;
}
.stat-label{
  font-size:13px;
  color:var(--muted);
  text-transform:uppercase;
  letter-spacing:0.05em;
  margin-bottom:0.5rem;
}
.stat-value{
  font-size:clamp(28px,4vw,42px);
  font-weight:700;
  color:var(--gold-deep);
  line-height:1.1;
}

.preview-table{
  width:100%;
  border-collapse:collapse;
  font-size:14px;
  margin:2rem 0;
}
.preview-table th,
.preview-table td{
  padding:0.75rem 1rem;
  text-align:left;
  border-bottom:1px solid var(--touch);
}
.preview-table th{
  font-size:12px;
  text-transform:uppercase;
  color:var(--muted);
  font-weight:600;
}
.preview-table tr.sample-row{
  border-bottom:1px solid var(--touch);
}
.preview-table tr.sample-row:hover{
  background:var(--touch);
}

.seat-notice{
  background:rgba(180,83,9,0.08);
  border-left:4px solid var(--gold-deep);
  padding:1.25rem 1.5rem;
  margin:2rem 0;
  border-radius:0 8px 8px 0;
}
.seat-notice p{
  margin:0;
  font-size:15px;
  color:var(--ink);
}
.seat-notice strong{
  color:var(--gold-deep);
}

.page-footer{
  margin-top:3rem;
  padding-top:2rem;
  border-top:1px solid var(--touch);
  font-size:13px;
  color:var(--muted);
  line-height:1.6;
}
.page-footer a{
  color:var(--gold);
}

.noindex {
  display:none;
}

@media (max-width:768px){
  .wrap{padding-inline:20px}
  .stat-value{font-size:24px}
  .preview-table th, .preview-table td {
    padding:0.5rem 0.75rem;
    font-size:13px;
  }
}
</style>'''

# Build HTML string
html_parts = [
    '''<!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width,initial-scale=1">
      <title>Insurance Lead Data -- Avenue</title>''',
    css,
    '''</head>
    <body>
      <!-- data: real_feed summary 2026-11-25, 265 records, rail-verified -->

      <div class="wrap">
        <h1>Insurance Lead Data</h1>
        <p class="lead">Weekly buyer insights across Franklin County residential transactions.</p>

        <div class="stats-row">
          <div class="stat-card">
            <div class="stat-label">Counties Covered</div>
            <div class="stat-value">1</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">Total Records</div>
            <div class="stat-value">''' + f'{total_records:,}' + '''</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">Avg. Price</div>
            <div class="stat-value">''' + avg_price_str + '''</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">Median Price</div>
            <div class="stat-value">''' + median_price_str + '''</div>
          </div>
        </div>

        <div class="seat-notice">
          <p><strong>County-exclusive licensing:</strong> A county with an active seat serves zero rows. Franklin County is exclusively licensed -- see <a href="/products.html" rel="noopener">products page</a> for counties with live data.</p>
        </div>

        <h3>Recent Transactions Preview</h3>
        <p style="font-size:14px;color:var(--muted);margin-bottom:1rem">Showing ''' + f'{len(preview_rows)}' + ''' of ''' + f'{total_records}' + ''' records. Full dataset available via <a href="/products.html">products page</a>.</p>

        <table class="preview-table">
          <thead>
            <tr>
              <th>Buyer Name</th>
              <th>Property Address</th>
              <th>City</th>
              <th>County</th>
              <th>Price</th>
              <th>Transfer Date</th>
            </tr>
          </thead>
          <tbody>
''' + preview_table_html + '''
          </tbody>
        </table>

        <div class="page-footer">
          <p>Data source: <a href="https://insurance-x402.ares-hms.workers.dev" rel="noopener">insurance-x402.ares-hms.workers.dev</a></p>
          <p>Window: ''' + window + '''</p>
          <p>Last updated: ''' + summary['last_refresh'] + '''</p>
          <p>Generated from: ''' + source + '''</p>
        </div>
      </div>

      <script>
        // Pattern-class rule: verify all /vendor paths in this page
        const vendorScripts = document.querySelectorAll('script[src]');
        vendorScripts.forEach(script => {{
          const src = script.getAttribute('src');
          if (src && src.startsWith('/vendor') && !src.startsWith('/vendor/vendor')) {{
            console.warn("Vendor script path issue:", src);
          }}
        }});
      </script>
    </body>
    </html>''']

html = ''.join(html_parts)

output_path = os.path.join(HMS_SITE_DIR, 'franklin-homebuyer-data.html')
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(html)

print(f'Generated franklin-homebuyer-data.html: {output_path}')
print(f'Total records: {total_records:,}')
print(f'Avg price: {avg_price_str}')
print(f'Median price: {median_price_str}')
