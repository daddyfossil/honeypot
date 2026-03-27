"""
HONEYPOT DECEPTION SYSTEM
Fake targets to trap attackers
Each trap = +80 risk points
"""

from flask import Flask, request, jsonify, render_template_string, make_response
from datetime import datetime
import json
import requests

app = Flask(__name__)

# Person 3's risk engine (update this when they give you their URL)
RISK_ENGINE_URL = "http://localhost:5001/trap_alert"

# Counter for tracking hits
hit_count = {
    "admin": 0,
    "salary": 0,
    "api": 0,
    "env": 0,
    "git": 0
}

def trigger_alert(request, trap_name):
    """Log the trap and send alert to Person 3"""
    
    # Update counter
    hit_count[trap_name] = hit_count.get(trap_name, 0) + 1
    
    # Create alert data
    alert = {
        "timestamp": datetime.utcnow().isoformat(),
        "trap_type": trap_name,
        "ip": request.remote_addr,
        "user_agent": request.headers.get("User-Agent", "unknown"),
        "path": request.path,
        "method": request.method,
        "risk_score": 80
    }
    
    # Save to log file
    with open("alerts.log", "a") as f:
        f.write(json.dumps(alert) + "\n")
    
    # Print to console
    print(f"\n🔥 TRAP: {trap_name}")
    print(f"   IP: {request.remote_addr}")
    print(f"   Path: {request.path}")
    print(f"   +80 RISK POINTS\n")
    
    # Send to Person 3
    try:
        requests.post(RISK_ENGINE_URL, json=alert, timeout=2)
        print(f"   ✅ Alert sent to Risk Engine")
    except:
        print(f"   ⚠️ Risk Engine not ready yet")
    
    return alert


# ============================================================
# TRAP 1: FAKE ADMIN PAGE
# ============================================================
@app.route('/admin-secret', methods=['GET', 'POST'])
def admin_trap():
    trigger_alert(request, "admin_panel")
    
    if request.method == 'POST':
        username = request.form.get('username', '')
        # Always say wrong password
        return render_template_string('''
        <html>
        <head><title>Access Denied</title></head>
        <body style="background:#1e1e2f; color:white; font-family:Arial; text-align:center; padding:100px;">
            <h2 style="color:#ff6b6b;">Access Denied</h2>
            <p>Invalid credentials for user: {{ user }}</p>
            <a href="/admin-secret" style="color:#667eea;">Try Again</a>
        </body>
        </html>
        ''', user=username), 401
    
    # Login page
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Admin Login</title>
        <style>
            body {
                font-family: Arial;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                margin: 0;
            }
            .box {
                background: white;
                padding: 40px;
                border-radius: 10px;
                width: 350px;
            }
            h2 { text-align: center; color: #333; }
            input {
                width: 100%;
                padding: 10px;
                margin: 10px 0;
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            button {
                width: 100%;
                padding: 10px;
                background: #667eea;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
            }
            .note {
                font-size: 12px;
                text-align: center;
                margin-top: 20px;
                color: #999;
            }
        </style>
    </head>
    <body>
        <div class="box">
            <h2>Admin Login</h2>
            <form method="POST">
                <input type="text" name="username" placeholder="Username">
                <input type="password" name="password" placeholder="Password">
                <button type="submit">Login</button>
            </form>
            <div class="note">Restricted Area</div>
        </div>
    </body>
    </html>
    ''')


# ============================================================
# TRAP 2: FAKE SALARY FILE
# ============================================================
@app.route('/files/salary.xlsx')
def salary_trap():
    trigger_alert(request, "salary_file")
    
    # Create fake Excel data in memory
    fake_data = """Employee ID,Name,Department,Salary
1001,John Doe,Engineering,145000
1002,Jane Smith,Sales,128000
1003,Admin User,Executive,250000
1004,Robert Chen,IT,175000
1005,Sarah Williams,HR,95000
"""
    
    response = make_response(fake_data)
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    response.headers['Content-Disposition'] = 'attachment; filename="confidential_salaries.xlsx"'
    return response


# ============================================================
# TRAP 3: FAKE API
# ============================================================
@app.route('/api/config')
def api_trap():
    trigger_alert(request, "api_endpoint")
    
    return jsonify({
        "status": "unauthorized",
        "message": "API key required",
        "server": "prod-01.internal",
        "database": {
            "host": "10.0.0.15",
            "port": 3306,
            "name": "production"
        }
    }), 401


# ============================================================
# TRAP 4: FAKE ENVIRONMENT FILE
# ============================================================
@app.route('/.env')
def env_trap():
    trigger_alert(request, "env_file")
    
    content = """# Environment Variables
DB_PASSWORD=FAKE_PASSWORD
API_SECRET=FAKE_SECRET_KEY
JWT_SECRET=FAKE_JWT_SECRET
"""
    response = make_response(content)
    response.headers['Content-Type'] = 'text/plain'
    return response


# ============================================================
# TRAP 5: FAKE GIT CONFIG
# ============================================================
@app.route('/.git/config')
def git_trap():
    trigger_alert(request, "git_config")
    
    content = """[core]
    repositoryformatversion = 0
[remote "origin"]
    url = https://github.com/company/private-repo.git
"""
    response = make_response(content)
    response.headers['Content-Type'] = 'text/plain'
    return response


# ============================================================
# STATUS PAGE (for monitoring)
# ============================================================
@app.route('/status')
def status():
    return jsonify({
        "system": "Honeypot Active",
        "traps_hit": hit_count,
        "total_hits": sum(hit_count.values())
    })


# ============================================================
# START THE SERVER
# ============================================================
if __name__ == '__main__':
    print("\n" + "="*50)
    print("🎭 HONEYPOT DECEPTION SYSTEM")
    print("="*50)
    print("\n📌 TRAPS (Attackers will find these):")
    print("   🔐 Admin:      http://127.0.0.1:5000/admin-secret")
    print("   📊 Salary:     http://127.0.0.1:5000/files/salary.xlsx")
    print("   🔌 API:        http://127.0.0.1:5000/api/config")
    print("   📁 Env:        http://127.0.0.1:5000/.env")
    print("   🐙 Git:        http://127.0.0.1:5000/.git/config")
    print("\n🔥 Each trap = +80 risk points")
    print("📝 Logs saved to: alerts.log")
    print("\n🚀 Server starting...\n")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)