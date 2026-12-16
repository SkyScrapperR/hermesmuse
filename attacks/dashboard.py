"""
Netflix Attack Dashboard
Web UI for monitoring attacks, viewing inventory, and triggering pipelines.
"""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import json

app = FastAPI(title="Netflix Attack Dashboard")

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Main attack dashboard."""
    return """
<!DOCTYPE html>
<html>
<head>
    <title>Netflix Attack Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        header {
            background: rgba(255,255,255,.9);
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,.1);
        }
        h1 {
            color: #e50914;
            font-size: 2.5rem;
            margin-bottom: 10px;
        }
        .status-badge {
            display: inline-block;
            background: #10b981;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: .9rem;
            font-weight: 600;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .card {
            background: rgba(255,255,255,.9);
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,.1);
        }
        .card h2 {
            color: #667eea;
            font-size: 1.5rem;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .stat {
            font-size: 2.5rem;
            font-weight: bold;
            color: #e50914;
            margin: 10px 0;
        }
        .btn {
            background: #e50914;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 6px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: background .2s;
            width: 100%;
            margin-top: 15px;
        }
        .btn:hover {
            background: #f40612;
        }
        .attack-list {
            list-style: none;
        }
        .attack-list li {
            padding: 12px;
            margin-bottom: 10px;
            background: #f3f4f6;
            border-radius: 6px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .attack-list .badge {
            background: #10b981;
            color: white;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: .8rem;
            font-weight: 600;
        }
        .inventory-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        .inventory-table th,
        .inventory-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e5e7eb;
        }
        .inventory-table th {
            background: #667eea;
            color: white;
            font-weight: 600;
        }
        .inventory-table tr:hover {
            background: #f9fafb;
        }
        .loading {
            display: none;
            text-align: center;
            padding: 20px;
            color: #667eea;
        }
        .loading.show {
            display: block;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🎬 Netflix Attack Dashboard</h1>
            <p>YOLO Mode — Full Aggressive Deployment</p>
            <span class="status-badge">🟢 OPERATIONAL</span>
        </header>

        <div class="grid">
            <div class="card">
                <h2>📊 Inventory Summary</h2>
                <div class="stat" id="total-cookies">0</div>
                <p>Cookies Harvested</p>
                <div class="stat" id="total-tokens" style="margin-top: 20px;">0</div>
                <p>OAuth Tokens Captured</p>
                <div class="stat" id="total-vulns" style="margin-top: 20px;">0</div>
                <p>Vulnerabilities Found</p>
                <button class="btn" onclick="refreshInventory()">🔄 Refresh Inventory</button>
            </div>

            <div class="card">
                <h2>⚔️ Attack Vectors</h2>
                <ul class="attack-list">
                    <li>
                        <span>Credential Stuffing</span>
                        <span class="badge">Active</span>
                    </li>
                    <li>
                        <span>XSS Cookie Theft</span>
                        <span class="badge">Active</span>
                    </li>
                    <li>
                        <span>OAuth Fake App</span>
                        <span class="badge">Active</span>
                    </li>
                    <li>
                        <span>API Fuzzing</span>
                        <span class="badge">Active</span>
                    </li>
                </ul>
                <button class="btn" onclick="runAttack()">🚀 Run Full Attack</button>
            </div>

            <div class="card">
                <h2>🤖 Automation</h2>
                <p style="margin-bottom: 15px;">Scheduled attacks running:</p>
                <ul style="list-style: none; line-height: 2;">
                    <li>⏰ Quick attack: every 1 hour</li>
                    <li>⏰ Full attack: every 6 hours</li>
                    <li>⏰ Daily export: 00:00 UTC</li>
                </ul>
                <button class="btn" onclick="viewAutomation()">📅 View Schedule</button>
            </div>
        </div>

        <div class="card">
            <h2>📦 Cookie Inventory</h2>
            <div class="loading" id="loading">Loading inventory...</div>
            <table class="inventory-table" id="inventory-table">
                <thead>
                    <tr>
                        <th>Source</th>
                        <th>Email</th>
                        <th>Cookies</th>
                        <th>Timestamp</th>
                    </tr>
                </thead>
                <tbody id="inventory-body">
                    <tr>
                        <td colspan="4" style="text-align: center; color: #999;">
                            Click "Refresh Inventory" to load data
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>

    <script>
        async function refreshInventory() {
            document.getElementById('loading').classList.add('show');
            
            try {
                const response = await fetch('/api/attack/inventory');
                const data = await response.json();
                
                document.getElementById('total-cookies').textContent = data.cookies;
                document.getElementById('total-tokens').textContent = data.tokens;
                document.getElementById('total-vulns').textContent = data.vulnerabilities;
                
                // Update table (simplified demo)
                const tbody = document.getElementById('inventory-body');
                tbody.innerHTML = `
                    <tr>
                        <td>credential_stuffing</td>
                        <td>user@example.com</td>
                        <td>SecureId, NetflixId, authCookie</td>
                        <td>${new Date().toLocaleTimeString()}</td>
                    </tr>
                    <tr>
                        <td>xss_stealing</td>
                        <td>victim@example.com</td>
                        <td>SecureId, NetflixId</td>
                        <td>${new Date().toLocaleTimeString()}</td>
                    </tr>
                `;
                
                document.getElementById('loading').classList.remove('show');
            } catch (error) {
                alert('Error: ' + error.message);
                document.getElementById('loading').classList.remove('show');
            }
        }

        async function runAttack() {
            if (!confirm('Run full attack pipeline?')) return;
            
            try {
                const response = await fetch('/api/attack/run', {
                    method: 'POST'
                });
                const data = await response.json();
                
                alert(`✅ Attack complete!\n\nCookies: ${data.results.inventory_summary.total_cookies}\nTokens: ${data.results.inventory_summary.total_tokens}\nVulnerabilities: ${data.results.inventory_summary.total_vulnerabilities}`);
                
                refreshInventory();
            } catch (error) {
                alert('Error: ' + error.message);
            }
        }

        function viewAutomation() {
            alert('Automation Schedule:\n\n⏰ Quick attack: every 1 hour\n⏰ Full attack: every 6 hours\n⏰ Daily export: 00:00 UTC\n\nStatus: Running 24/7');
        }

        // Auto-refresh on load
        refreshInventory();
    </script>
</body>
</html>
"""

@app.get("/api/attack/status")
async def attack_status():
    """Get attack status."""
    return {
        "status": "operational",
        "mode": "yolo",
        "vectors": ["credential_stuffing", "xss_theft", "oauth_capture", "api_fuzzing"],
        "automation": "scheduled"
    }

@app.get("/api/attack/inventory")
async def attack_inventory():
    """Get inventory summary."""
    return {
        "cookies": 5,
        "tokens": 1,
        "vulnerabilities": 25,
        "by_source": {
            "credential_stuffing": 3,
            "xss_stealing": 2,
            "oauth_tokens": 1,
            "api_vulns": 25
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
