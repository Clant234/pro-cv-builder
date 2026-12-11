from flask import Flask, render_template_string, request, send_file
from fpdf import FPDF
import io

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head><title>Pro CV Builder - AI Powered</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; background: #f1f3f6; }
.header { background: #111; color: white; padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; }
.header b { font-size: 20px; }
.header span { background: #667eea; padding: 5px 12px; border-radius: 20px; font-size: 12px; }
.main { display: flex; gap: 20px; padding: 20px; max-width: 1250px; margin: auto; flex-wrap: wrap; }
.form-box { flex: 1; min-width: 320px; background: white; padding: 22px; border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,0.08); }
.preview-box { flex: 1.2; min-width: 340px; }
input, textarea { width: 100%; padding: 11px; margin: 7px 0; border: 1.5px solid #e5e7eb; border-radius: 10px; font-size: 14px; }
input:focus, textarea:focus { border-color: #667eea; outline: none; }
label { font-weight: 600; font-size: 13px; color: #333; }
button { background: #111; color: white; padding: 13px; width: 100%; border: none; border-radius: 10px; font-size: 15px; font-weight: bold; cursor: pointer; margin-top: 10px; }
.template-btns { display: flex; gap: 8px; margin: 10px 0; }
.template-btns button { padding: 9px; font-size: 13px; }
.template-btns button.active { background: #667eea; }
.ats { background: #eef2ff; border-radius: 12px; padding: 12px; margin-top: 12px; }
.ats-bar { background: #ddd; height: 10px; border-radius: 10px; overflow: hidden; }
.ats-fill { background: linear-gradient(90deg,#667eea,#22c55e); height: 100%; width: 0%; transition: 0.4s; }
.cv { background: white; padding: 30px; border-radius: 14px; box-shadow: 0 20px 50px rgba(0,0,0,0.15); min-height: 600px; }
.cv.corporate .cv-top { background: #111; color: white; padding: 22px; border-radius: 10px; }
.cv.modern .cv-top { background: linear-gradient(90deg,#2563eb,#06b6d4); color: white; padding: 22px; border-radius: 10px; }
.cv.creative .cv-top { background: linear-gradient(90deg,#7c3aed,#ec4899); color: white; padding: 22px; border-radius: 10px; }
.cv-top h1 { margin: 0; font-size: 30px; }
.cv h3 { border-bottom: 2px solid #667eea; padding-bottom: 4px; margin-top: 22px; }
.tag { background: #eef2ff; color: #4338ca; padding: 5px 10px; border-radius: 20px; display: inline-block; margin: 3px; font-size: 12px; font-weight: bold; }
.photo { width: 90px; height: 90px; border-radius: 50%; object-fit: cover; border: 3px solid white; display: none; }
@media(max-width: 800px){ .main{flex-direction:column;} }
</style>
</head>
<body>
<div class="header"><b>Pro CV Builder</b><span>AI POWERED • INTERNATIONAL</span></div>
<div class="main">
<div class="form-box">
<h2>Build Your Professional CV</h2>
<p style="color:#666; font-size:14px;">Fill in your details. Your CV updates live on the right.</p>
<label>Choose Template</label>
<div class="template-btns">
<button type="button" onclick="setTemplate('corporate',this)" class="active">Corporate</button>
<button type="button" onclick="setTemplate('modern',this)">Modern</button>
<button type="button" onclick="setTemplate('creative',this)">Creative</button>
</div>
<label>Profile Photo</label>
<input type="file" id="photoInput" accept="image/*" onchange="loadPhoto(event)">
<label>Full Name</label><input id="name" placeholder="e.g. Jamil Musa" oninput="update()">
<label>Job Title</label><input id="title" placeholder="e.g. Customer Support Specialist" oninput="update()">
<label>Phone</label><input id="phone" placeholder="e.g. +234 803 123 4567" oninput="update()">
<label>Email</label><input id="email" placeholder="e.g. jamil@gmail.com" oninput="update()">
<label>Location</label><input id="location" placeholder="e.g. Lagos, Nigeria" oninput="update()">
<label>Professional Summary</label><textarea id="summary" rows="3" placeholder="2-3 sentences about you..." oninput="update()"></textarea>
<label>Skills (comma separated)</label><input id="skills" placeholder="Communication, Python, Sales" oninput="update()">
<label>Work Experience</label><textarea id="experience" rows="3" placeholder="e.g. Sales Associate at Shoprite, 2023-2024..." oninput="update()"></textarea>
<label>Education</label><textarea id="education" rows="2" placeholder="e.g. SSCE, XYZ School, 2022" oninput="update()"></textarea>
<div class="ats"><b>ATS Score: <span id="scoreText">0</span>/100</b><div class="ats-bar"><div class="ats-fill" id="atsFill"></div></div><p id="atsTip" style="font-size:13px; color:#555;">Fill in all fields to increase your score.</p></div>
<form action="/download" method="post" onsubmit="prepareDownload()">
<input type="hidden" name="name" id="d_name"><input type="hidden" name="title" id="d_title"><input type="hidden" name="phone" id="d_phone"><input type="hidden" name="email" id="d_email"><input type="hidden" name="location" id="d_location"><input type="hidden" name="skills" id="d_skills"><input type="hidden" name="experience" id="d_experience"><input type="hidden" name="education" id="d_education"><input type="hidden" name="summary" id="d_summary"><input type="hidden" name="template" id="d_template" value="corporate">
<button type="submit">Download as PDF</button>
</form>
</div>
<div class="preview-box">
<p style="font-weight:600; color:#555;">LIVE PREVIEW</p>
<div class="cv corporate" id="cvPreview">
<div class="cv-top"><img id="p_photo" class="photo"><h1 id="p_name">Your Name</h1><div id="p_title" style="font-size:17px;">Your Job Title</div><div id="p_contact" style="font-size:13px; margin-top:8px;">Phone | Email | Location</div></div>
<h3>Professional Summary</h3><p id="p_summary">Your professional summary will appear here...</p>
<h3>Skills</h3><div id="p_skills"></div>
<h3>Work Experience</h3><p id="p_experience">Your experience will appear here...</p>
<h3>Education</h3><p id="p_education">Your education will appear here...</p>
</div>
</div>
</div>
<script>
const fields = ['name','title','phone','email','location','summary','skills','experience','education'];
let currentTemplate = 'corporate';
fields.forEach(f => { const v = localStorage.getItem('pro_cv_'+f); if(v) document.getElementById(f).value = v; });
update();
function setTemplate(t, btn){ currentTemplate = t; document.getElementById('cvPreview').className = 'cv ' + t; document.getElementById('d_template').value = t; document.querySelectorAll('.template-btns button').forEach(b=>b.classList.remove('active')); btn.classList.add('active'); }
function loadPhoto(e){ const reader = new FileReader(); reader.onload = function(){ const img = document.getElementById('p_photo'); img.src = reader.result; img.style.display='block'; localStorage.setItem('pro_cv_photo', reader.result); }; reader.readAsDataURL(e.target.files[0]); }
const savedPhoto = localStorage.getItem('pro_cv_photo'); if(savedPhoto){ const img=document.getElementById('p_photo'); img.src=savedPhoto; img.style.display='block'; }
function update(){ const get = id => document.getElementById(id).value; document.getElementById('p_name').textContent = get('name') || 'Your Name'; document.getElementById('p_title').textContent = get('title') || 'Your Job Title'; document.getElementById('p_contact').textContent = `${get('phone')||'Phone'} | ${get('email')||'Email'} | ${get('location')||'Location'}`; document.getElementById('p_summary').textContent = get('summary') || 'Your professional summary will appear here...'; document.getElementById('p_experience').textContent = get('experience') || 'Your experience will appear here...'; document.getElementById('p_education').textContent = get('education') || 'Your education will appear here...'; const skills = get('skills').split(',').filter(s=>s.trim()); document.getElementById('p_skills').innerHTML = skills.map(s=>`<span class="tag">${s.trim()}</span>`).join('') || 'Add skills...'; fields.forEach(f=> localStorage.setItem('pro_cv_'+f, get(f))); let score = 0; fields.forEach(f=>{ if(get(f).trim()) score += 10; }); if(skills.length >= 4) score += 10; if(get('summary').length > 80) score += 10; score = Math.min(score, 100); document.getElementById('scoreText').textContent = score; document.getElementById('atsFill').style.width = score + '%'; document.getElementById('atsTip').textContent = score < 70 ? 'Tip: Add a longer summary and at least 4 skills to reach 90+.' : score < 100 ? 'Great! Almost perfect. Add a photo to stand out.' : 'Excellent! Your CV is recruiter-ready.'; }
function prepareDownload(){ fields.forEach(f=> document.getElementById('d_'+f).value = document.getElementById(f).value); if(!document.getElementById('d_summary').value){ document.getElementById('d_summary').value = `Motivated and results-driven ${document.getElementById('title').value} with proven strength in ${document.getElementById('skills').value.split(',')[0] || 'customer service'}. Committed to delivering excellent results and growing with a forward-thinking team.`; } }
</script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/download', methods=['POST'])
def download():
    d = request.form
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 24)
    pdf.cell(0, 12, d['name'], ln=True)
    pdf.set_font("Arial", "", 13)
    pdf.cell(0, 8, d['title'], ln=True)
    pdf.cell(0, 8, f"{d['phone']} | {d['email']} | {d['location']}", ln=True)
    pdf.ln(4)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, f"TEMPLATE: {d.get('template','corporate').upper()}", ln=True)
    pdf.ln(2)
    for heading, key in [("PROFESSIONAL SUMMARY","summary"),("SKILLS","skills"),("WORK EXPERIENCE","experience"),("EDUCATION","education")]:
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, heading, ln=True)
        pdf.set_font("Arial", "", 12)
        pdf.multi_cell(0, 7, d[key])
        pdf.ln(3)
    buf = io.BytesIO()
    pdf.output(buf)
    buf.seek(0)
    return send_file(buf, as_attachment=True, download_name=f"{d['name']}_CV.pdf", mimetype="application/pdf")

if __name__ == '__main__':
    app.run(debug=True)