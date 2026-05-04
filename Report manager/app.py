# BloodOra Advanced Report System (Web + PDF + Print)

from flask import Flask, render_template_string, request, redirect, send_file
import json, os, webbrowser
from threading import Timer
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)
DATA_FILE = "reports.json"

# Load data
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        reports = json.load(f)
else:
    reports = {}

# Save data
def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(reports, f, indent=4)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>BloodOra Report System</title>
<style>
body { font-family: Arial; background:#f5f5f5; padding:20px; }
.container { max-width:900px; margin:auto; background:white; padding:20px; border-radius:10px; }
h1 { color:red; text-align:center; }
.header { text-align:center; margin-bottom:20px; }
input, textarea, select { width:100%; padding:10px; margin:5px 0; }
button { padding:10px; background:red; color:white; border:none; margin-top:5px; }
table { width:100%; margin-top:20px; border-collapse: collapse; }
th, td { border:1px solid #ddd; padding:10px; }
th { background:red; color:white; }
.report-box { border:1px solid #000; padding:15px; margin-top:20px; }
</style>
</head>
<body>
<div class="container">

<div class="header">
<h1>BloodOra</h1>
<p>Website: bloodora.site | Email: info@bloodora.site | Phone: 01709202140</p>
</div>

<h2>Create Report</h2>
<form method="POST" action="/add">
<select name="type">
<option>Blood Test</option>
<option>Blood Donation</option>
</select>
<input name="id" placeholder="Report ID" required>
<input name="name" placeholder="Patient/Donor Name">
<textarea name="details" placeholder="Medical Details / Notes"></textarea>
<button type="submit">Save Report</button>
</form>

<h2>Search Report</h2>
<form method="GET" action="/search">
<input name="id" placeholder="Enter ID">
<button type="submit">Search</button>
</form>

{% if result %}
<div class="report-box">
<h2>Medical Report</h2>
<p><b>ID:</b> {{result['id']}}</p>
<p><b>Type:</b> {{result['type']}}</p>
<p><b>Name:</b> {{result['name']}}</p>
<p><b>Details:</b> {{result['details']}}</p>

<a href="/pdf/{{result['id']}}"><button>Download PDF</button></a>
<button onclick="window.print()">Print</button>
</div>
{% endif %}

<h2>All Reports</h2>
<table>
<tr><th>ID</th><th>Type</th><th>Name</th></tr>
{% for rid, r in reports.items() %}
<tr>
<td>{{rid}}</td>
<td>{{r['type']}}</td>
<td>{{r['name']}}</td>
</tr>
{% endfor %}
</table>

</div>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML, reports=reports)

@app.route("/add", methods=["POST"])
def add():
    rid = request.form["id"]
    reports[rid] = {
        "type": request.form["type"],
        "name": request.form["name"],
        "details": request.form["details"]
    }
    save_data()
    return redirect("/")

@app.route("/search")
def search():
    rid = request.args.get("id")
    result = None
    if rid in reports:
        r = reports[rid]
        result = {"id": rid, "type": r['type'], "name": r['name'], "details": r['details']}
    return render_template_string(HTML, reports=reports, result=result)

# PDF Generation
@app.route("/pdf/<rid>")
def pdf(rid):
    if rid not in reports:
        return "Not Found"

    r = reports[rid]
    file_path = f"report_{rid}.pdf"

    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()

    content = []
    content.append(Paragraph("BloodOra Medical Report", styles['Title']))
    content.append(Spacer(1, 10))
    content.append(Paragraph("Website: bloodora.site", styles['Normal']))
    content.append(Paragraph("Email: info@bloodora.site", styles['Normal']))
    content.append(Paragraph("Phone: 01709202140", styles['Normal']))
    content.append(Spacer(1, 20))

    content.append(Paragraph(f"Report ID: {rid}", styles['Normal']))
    content.append(Paragraph(f"Type: {r['type']}", styles['Normal']))
    content.append(Paragraph(f"Name: {r['name']}", styles['Normal']))
    content.append(Paragraph(f"Details: {r['details']}", styles['Normal']))

    doc.build(content)

    return send_file(file_path, as_attachment=True)

# Auto open browser
def open_browser():
    webbrowser.open("http://127.0.0.1:5000")

if __name__ == "__main__":
    Timer(1, open_browser).start()
    app.run()
