from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from io import BytesIO
import os

app = Flask(__name__)
app.secret_key = "secret_key_123" # مفتاح سري للجلسة
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cloud_storage.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# قاعدة بيانات الملفات
class UserFile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(100))
    data = db.Column(db.LargeBinary)
    owner = db.Column(db.String(50))

with app.app_context():
    db.create_all()

# تعريف 20 حساباً (admin1 إلى admin20) بكلمة سر 1234
USERS = {f"admin{i}": "1234" for i in range(1, 21)}

# الصفحة الرئيسية (واجهة الدخول الخاصة بك)
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # التحقق من البيانات
        if username in USERS and USERS[username] == password:
            session['user'] = username
            return redirect(url_for('dashboard'))
        else:
            flash("اسم المستخدم أو كلمة المرور غير صحيحة")
            
    return render_template('index.html')

# لوحة التحكم لعرض الملفات
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    files = UserFile.query.filter_by(owner=session['user']).all()
    return render_template('dashboard.html', files=files, username=session['user'])

# وظيفة الرفع
@app.route('/upload', methods=['POST'])
def upload():
    if 'user' not in session: return redirect(url_for('login'))
    
    file = request.files.get('file')
    if file:
        new_file = UserFile(filename=file.filename, data=file.read(), owner=session['user'])
        db.session.add(new_file)
        db.session.commit()
    return redirect(url_for('dashboard'))

# وظيفة التحميل
@app.route('/download/<int:file_id>')
def download(file_id):
    if 'user' not in session: return redirect(url_for('login'))
    
    file_record = UserFile.query.get_or_404(file_id)
    # التأكد أن الملف يخص المستخدم الحالي
    if file_record.owner == session['user']:
        return send_file(BytesIO(file_record.data), download_name=file_record.filename, as_attachment=True)
    return "غير مسموح لك بالوصول لهذا الملف"

# تسجيل الخروج
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True)