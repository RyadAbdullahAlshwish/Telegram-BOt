# admin_panel.py
import os
import json
from flask import Flask, jsonify, render_template_string, redirect

DATA_FILE = "inquiries.json"
PORT = 8080

app = Flask(__name__)

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"requests": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(d):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

@app.route("/")
def home():
    return redirect("/admin")

@app.route("/admin")
def admin_panel():
    data = load_data()
    requests = data.get("requests", [])

    # تقسيم البيانات
    unhandled = [r for r in requests if not r.get("handled")]
    handled = [r for r in requests if r.get("handled")]
    users = list({r.get("user_id","-"): r.get("name","-") for r in requests}.values())
    stats = {
        "total_requests": len(requests),
        "handled": len(handled),
        "unhandled": len(unhandled),
        "unique_users": len(users)
    }

    return render_template_string("""
    <!doctype html>
    <html lang="ar">
    <head>
        <meta charset="UTF-8">
        <title>لوحة تحكم البوت</title>
        <style>
            body { font-family: Arial, sans-serif; direction: rtl; margin: 20px; background: #f0f0f0; }
            .tabs { overflow: hidden; background: #fff; border-radius: 5px; margin-bottom: 20px; }
            .tabs button { background: #ddd; float: right; border: none; outline: none; cursor: pointer; padding: 10px 20px; transition: 0.3s; font-size: 16px;}
            .tabs button.active { background: #4CAF50; color: white; }
            .tab-content { display: none; background: white; padding: 20px; border-radius: 5px; }
            table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: right; }
            th { background-color: #4CAF50; color: white; }
            tr:nth-child(even){background-color: #f2f2f2;}
            a.button { background-color: #008CBA; color: white; padding: 5px 10px; text-decoration: none; border-radius: 5px;}
        </style>
    </head>
    <body>
        <h2>📋 لوحة تحكم البوت</h2>

        <div class="tabs">
            <button class="tablink active" onclick="openTab(event,'all')">الطلبات والحجوزات</button>
            <button class="tablink" onclick="openTab(event,'unhandled')">الطلبات غير المعالجة</button>
            <button class="tablink" onclick="openTab(event,'handled')">الطلبات المعالجة</button>
            <button class="tablink" onclick="openTab(event,'users')">المستخدمين</button>
            <button class="tablink" onclick="openTab(event,'stats')">الإحصائيات</button>
        </div>

        <!-- الطلبات والحجوزات -->
        <div id="all" class="tab-content" style="display:block;">
            <h3>📌 جميع الطلبات والحجوزات</h3>
            <table>
                <tr><th>#</th><th>المستخدم</th><th>الرسالة</th><th>الوقت</th><th>الحالة</th><th>إجراء</th></tr>
                {% for req in requests[::-1] %}
                <tr>
                    <td>{{ loop.index }}</td>
                    <td>{{ req.get('name','-') }} ({{ req.get('user_id','-') }})</td>
                    <td>{{ req.get('message','-') }}</td>
                    <td>{{ req.get('time','-') }}</td>
                    <td>{{ req.get('handled','❌') }}</td>
                    <td>
                        {% if not req.get('handled') %}
                        <a class="button" href="/admin/handle/{{ loop.index0 }}">✅ تم</a>
                        {% else %}-{% endif %}
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>

        <!-- الطلبات غير المعالجة -->
        <div id="unhandled" class="tab-content">
            <h3>⚠️ الطلبات غير المعالجة</h3>
            <table>
                <tr><th>#</th><th>المستخدم</th><th>الرسالة</th><th>الوقت</th><th>إجراء</th></tr>
                {% for req in unhandled[::-1] %}
                <tr>
                    <td>{{ loop.index }}</td>
                    <td>{{ req.get('name','-') }} ({{ req.get('user_id','-') }})</td>
                    <td>{{ req.get('message','-') }}</td>
                    <td>{{ req.get('time','-') }}</td>
                    <td><a class="button" href="/admin/handle/{{ loop.index0 }}">✅ تم</a></td>
                </tr>
                {% endfor %}
            </table>
        </div>

        <!-- الطلبات المعالجة -->
        <div id="handled" class="tab-content">
            <h3>✅ الطلبات المعالجة</h3>
            <table>
                <tr><th>#</th><th>المستخدم</th><th>الرسالة</th><th>الوقت</th></tr>
                {% for req in handled[::-1] %}
                <tr>
                    <td>{{ loop.index }}</td>
                    <td>{{ req.get('name','-') }} ({{ req.get('user_id','-') }})</td>
                    <td>{{ req.get('message','-') }}</td>
                    <td>{{ req.get('time','-') }}</td>
                </tr>
                {% endfor %}
            </table>
        </div>

        <!-- المستخدمين -->
        <div id="users" class="tab-content">
            <h3>👥 المستخدمين</h3>
            <ul>
                {% for u in users %}
                <li>{{ u }}</li>
                {% endfor %}
            </ul>
        </div>

        <!-- الإحصائيات -->
        <div id="stats" class="tab-content">
            <h3>📊 الإحصائيات</h3>
            <p>إجمالي الطلبات: {{ stats.total_requests }}</p>
            <p>الطلبات المعالجة: {{ stats.handled }}</p>
            <p>الطلبات غير المعالجة: {{ stats.unhandled }}</p>
            <p>عدد المستخدمين الفريدين: {{ stats.unique_users }}</p>
            <canvas id="chart" width="400" height="200"></canvas>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <script>
            function openTab(evt, tabName) {
                let tabcontent = document.getElementsByClassName("tab-content");
                for (let i = 0; i < tabcontent.length; i++) { tabcontent[i].style.display = "none"; }
                let tablinks = document.getElementsByClassName("tablink");
                for (let i = 0; i < tablinks.length; i++) { tablinks[i].className = tablinks[i].className.replace(" active", ""); }
                document.getElementById(tabName).style.display = "block";
                evt.currentTarget.className += " active";
            }

            const ctx = document.getElementById('chart').getContext('2d');
            const chart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['المعالجه', 'غير المعالج'],
                    datasets: [{
                        label: 'عدد الطلبات',
                        data: [{{ stats.handled }}, {{ stats.unhandled }}],
                        backgroundColor: ['#4CAF50', '#f44336']
                    }]
                },
                options: { responsive: true, plugins: { legend: { display: false } } }
            });
        </script>

    </body>
    </html>
    """, requests=requests, unhandled=unhandled, handled=handled, users=users, stats=stats)

@app.route("/admin/handle/<int:idx>")
def handle_request(idx):
    data = load_data()
    requests = data.get("requests", [])
    if idx < len(requests):
        requests[idx]["handled"] = "✅ تم"
        save_data(data)
    return redirect("/admin")

@app.route("/status")
def status():
    return jsonify({"status": "running"}), 200

def main():
    app.run(host="0.0.0.0", port=PORT)

if __name__ == "__main__":
    main()
