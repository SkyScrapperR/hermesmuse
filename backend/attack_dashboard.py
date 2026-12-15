"""
Netflix Attack Dashboard
Web UI for monitoring attacks and viewing inventory.
"""
import json
from datetime import datetime


def generate_dashboard_html() -> str:
    """Generate attack dashboard HTML."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Netflix Attack Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #fff;
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        header {
            text-align: center;
            margin-bottom: 40px;
            padding: 30px;
            background: rgba(229, 9, 20, 0.1);
            border-radius: 10px;
            border: 1px solid rgba(229, 9, 20, 0.3);
        }
        h1 {
            color: #e50914;
            font-size: 2.5rem;
            margin-bottom: 10px;
        }
        .subtitle {
            color: #b3b3b3;
            font-size: 1.1rem;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        .stat-card {
            background: rgba(255, 255, 255, 0.05);
            padding: 25px;
            border-radius: 10px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: transform 0.2s;
        }
        .stat-card:hover {
            transform: translateY(-5px);
            border-color: #e50914;
        }
        .stat-number {
            font-size: 3rem;
            font-weight: bold;
            color: #e50914;
            margin-bottom: 10px;
        }
        .stat-label {
            color: #b3b3b3;
            font-size: 1rem;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .section {
            background: rgba(255, 255, 255, 0.05);
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .section h2 {
            color: #e50914;
            margin-bottom: 20px;
            font-size: 1.8rem;
        }
        .attack-button {
            background: #e50914;
            color: white;
            border: none;
            padding: 15px 30px;
            font-size: 1.1rem;
            border-radius: 5px;
            cursor: pointer;
            margin-right: 10px;
            margin-bottom: 10px;
            transition: background 0.2s;
        }
        .attack-button:hover {
            background: #f40612;
        }
        .inventory-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        .inventory-table th {
            background: rgba(229, 9, 20, 0.2);
            padding: 15px;
            text-align: left;
            font-weight: 600;
            border-bottom: 2px solid #e50914;
        }
        .inventory-table td {
            padding: 12px 15px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        .inventory-table tr:hover {
            background: rgba(255, 255, 255, 0.05);
        }
        .badge {
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .badge-success {
            background: rgba(34, 197, 94, 0.2);
            color: #22c55e;
        }
        .badge-warning {
            background: rgba(251, 191, 36, 0.2);
            color: #fbbf24;
        }
        .badge-danger {
            background: rgba(239, 68, 68, 0.2);
            color: #ef4444;
        }
        .vuln-list {
            list-style: none;
        }
        .vuln-list li {
            padding: 12px;
            margin-bottom: 10px;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 5px;
            border-left: 4px solid #e50914;
        }
        .refresh-btn {
            position: fixed;
            bottom: 30px;
            right: 30px;
            background: #e50914;
            color: white;
            border: none;
            padding: 15px 25px;
            border-radius: 50px;
            cursor: pointer;
            font-size: 1rem;
            box-shadow: 0 4px 15px rgba(229, 9, 20, 0.4);
            transition: all 0.2s;
        }
        .refresh-btn:hover {
            transform: scale(1.05);
            box-shadow: 0 6px 20px rgba(229, 9, 20, 0.6);
        }
        .loading {
            text-align: center;
            padding: 40px;
            color: #b3b3b3;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🎬 Netflix Attack Dashboard</h1>
            <p class="subtitle">YOLO Mode — Full Spectrum Attack Pipeline</p>
        </header>

        <div class="stats-grid" id="stats-grid">
            <div class="stat-card">
                <div class="stat-number" id="total-cookies">0</div>
                <div class="stat-label">Cookies Harvested</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="total-tokens">0</div>
                <div class="stat-label">Tokens Captured</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="total-vulns">0</div>
                <div class="stat-label">Vulnerabilities Found</div>
            </div>
            <div class="stat-card">
                <div class="stat-number" id="total-attacks">0</div>
                <div class="stat-label">Attacks Run</div>
            </div>
        </div>

        <div class="section">
            <h2>⚡ Run Attack</h2>
            <button class="attack-button" onclick="runAttack('full')">🚀 Full Attack</button>
            <button class="attack-button" onclick="runAttack('quick')">⚡ Quick Attack</button>
            <button class="attack-button" onclick="runAttack('credential')">🔑 Credential Stuffing</button>
            <button class="attack-button" onclick="runAttack('xss')">🍪 XSS Cookie Theft</button>
            <button class="attack-button" onclick="runAttack('oauth')">🔐 OAuth Capture</button>
            <button class="attack-button" onclick="runAttack('fuzz')">🔍 API Fuzzing</button>
        </div>

        <div class="section">
            <h2>🍪 Cookie Inventory</h2>
            <div id="cookie-inventory">
                <div class="loading">Loading inventory...</div>
            </div>
        </div>

        <div class="section">
            <h2>🔓 Vulnerabilities Found</h2>
            <ul class="vuln-list" id="vuln-list">
                <div class="loading">Loading vulnerabilities...</div>
            </ul>
        </div>

        <div class="section">
            <h2>📜 Attack History</h2>
            <div id="attack-history">
                <div class="loading">Loading history...</div>
            </div>
        </div>
    </div>

    <button class="refresh-btn" onclick="refreshDashboard()">🔄 Refresh</button>

    <script>
        const API_BASE = '/api/attack';

        async function fetchJSON(url) {
            const response = await fetch(url);
            return await response.json();
        }

        async function refreshDashboard() {
            try {
                // Fetch status
                const status = await fetchJSON(`${API_BASE}/status`);
                
                // Update stats
                document.getElementById('total-cookies').textContent = status.inventory.cookies;
                document.getElementById('total-tokens').textContent = status.inventory.tokens;
                document.getElementById('total-vulns').textContent = status.inventory.vulnerabilities;
                document.getElementById('total-attacks').textContent = status.total_attacks;

                // Fetch inventory
                const inventory = await fetchJSON(`${API_BASE}/inventory`);
                updateCookieInventory(inventory.cookies);
                updateVulnList(inventory.vulnerabilities);

                // Fetch history
                const history = await fetchJSON(`${API_BASE}/history?limit=5`);
                updateAttackHistory(history);

            } catch (error) {
                console.error('Dashboard error:', error);
            }
        }

        function updateCookieInventory(cookies) {
            const container = document.getElementById('cookie-inventory');
            if (cookies.length === 0) {
                container.innerHTML = '<p>No cookies harvested yet. Run an attack to start harvesting.</p>';
                return;
            }

            let html = '<table class="inventory-table"><thead><tr><th>Source</th><th>Email</th><th>Cookies</th><th>Status</th></tr></thead><tbody>';
            
            cookies.slice(0, 10).forEach(cookie => {
                const cookieNames = Object.keys(cookie.cookies).join(', ');
                html += `<tr>
                    <td><span class="badge badge-success">${cookie.source}</span></td>
                    <td>${cookie.email}</td>
                    <td>${cookieNames}</td>
                    <td><span class="badge badge-success">Active</span></td>
                </tr>`;
            });
            
            html += '</tbody></table>';
            if (cookies.length > 10) {
                html += `<p style="margin-top: 15px; color: #b3b3b3;">Showing 10 of ${cookies.length} cookies</p>`;
            }
            
            container.innerHTML = html;
        }

        function updateVulnList(vulns) {
            const container = document.getElementById('vuln-list');
            if (vulns.length === 0) {
                container.innerHTML = '<p>No vulnerabilities found yet. Run API fuzzing to discover issues.</p>';
                return;
            }

            let html = '';
            vulns.slice(0, 10).forEach(vuln => {
                const badgeClass = vuln.data_exposed ? 'badge-danger' : 'badge-warning';
                html += `<li>
                    <strong>${vuln.type}</strong> — ${vuln.endpoint}<br>
                    <span class="badge ${badgeClass}">${vuln.data_exposed ? 'Data Exposed' : 'Potential Issue'}</span>
                </li>`;
            });
            
            if (vulns.length > 10) {
                html += `<li style="border-left-color: #b3b3b3;">Showing 10 of ${vulns.length} vulnerabilities</li>`;
            }
            
            container.innerHTML = html;
        }

        function updateAttackHistory(history) {
            const container = document.getElementById('attack-history');
            if (history.length === 0) {
                container.innerHTML = '<p>No attacks run yet. Click a button above to start attacking.</p>';
                return;
            }

            let html = '<table class="inventory-table"><thead><tr><th>Time</th><th>Type</th><th>Status</th></tr></thead><tbody>';
            
            history.forEach(attack => {
                const time = new Date(attack.timestamp * 1000).toLocaleString();
                html += `<tr>
                    <td>${time}</td>
                    <td><span class="badge badge-success">${attack.type}</span></td>
                    <td><span class="badge badge-success">Completed</span></td>
                </tr>`;
            });
            
            html += '</tbody></table>';
            container.innerHTML = html;
        }

        async function runAttack(type) {
            try {
                const response = await fetch(`${API_BASE}/run`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ type: type })
                });
                
                const result = await response.json();
                alert(`✅ Attack completed: ${result.attack_id}`);
                
                // Refresh dashboard after attack
                setTimeout(refreshDashboard, 1000);
                
            } catch (error) {
                alert(`❌ Attack failed: ${error.message}`);
            }
        }

        // Auto-refresh every 30 seconds
        setInterval(refreshDashboard, 30000);

        // Initial load
        refreshDashboard();
    </script>
</body>
</html>"""


if __name__ == '__main__':
    html = generate_dashboard_html()
    with open('attack_dashboard.html', 'w') as f:
        f.write(html)
    print("✅ Dashboard generated: attack_dashboard.html")
