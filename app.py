from flask import Flask, render_template, redirect, url_for, flash, request, session, g
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
import os
from models import db, User, Project
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'
# Connect to SQLite for dev ease, allow user to override with MYSQL via env var if they want.
database_uri = 'sqlite:///site.db'
app.config['SQLALCHEMY_DATABASE_URI'] = database_uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

csrf = CSRFProtect(app)
db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

# --- Language Helpers ---
DEFAULT_LANG = 'en'
SUPPORTED_LANGS = ['en', 'ar']

@app.before_request
def set_lang_context():
    lang = request.args.get('lang')
    if lang and lang in SUPPORTED_LANGS:
        session['lang'] = lang
    
    g.lang = session.get('lang', DEFAULT_LANG)
    g.dir = 'rtl' if g.lang == 'ar' else 'ltr'
    
    # Translations Mapping (Ideally move to separate JSON files later)
    translations_en = {
        'home': 'Home', 'projects': 'Projects', 'skills': 'Skills', 'contact': 'Contact',
        'admin_panel': 'Admin Panel', 'dashboard': 'Dashboard', 'logout': 'Logout',
        'view_project': 'View Project', 'technologies': 'Technologies',
        'hero_title': 'Data Analyst & Visualization Expert',
        'hero_subtitle': 'Transforming raw data into actionable insights with Python, SQL, and Power BI.',
        'contact_me': 'Contact Me',
        'admin_login': 'Admin Login',
        'username': 'Username', 'password': 'Password', 'login': 'Login',
        'settings': 'Settings', 'create_project': 'Create Project',
        'edit': 'Edit', 'delete': 'Delete', 'save': 'Save', 'cancel': 'Cancel',
        'old_password': 'Old Password', 'new_password': 'New Password', 'confirm_password': 'Confirm Password',
        'change_credentials': 'Change Credentials'
    }
    
    translations_ar = {
        'home': 'الرئيسية', 'projects': 'المشاريع', 'skills': 'المهارات', 'contact': 'تواصل معي',
        'admin_panel': 'لوحة الإدارة', 'dashboard': 'لوحة التحكم', 'logout': 'تسجيل الخروج',
        'view_project': 'عرض المشروع', 'technologies': 'التقنيات المستخدمة',
        'hero_title': 'محلل بيانات وخبير تصور بياني',
        'hero_subtitle': 'تحويل البيانات الخام إلى رؤى قابلة للتنفيذ باستخدام Python و SQL و Power BI.',
        'contact_me': 'تواصل معي',
        'admin_login': 'دخول المسؤول',
        'username': 'اسم المستخدم', 'password': 'كلمة المرور', 'login': 'دخول',
        'settings': 'الإعدادات', 'create_project': 'إضافة مشروع جديد',
        'edit': 'تعديل', 'delete': 'حذف', 'save': 'حفظ', 'cancel': 'إلغاء',
        'old_password': 'كلمة المرور القديمة', 'new_password': 'كلمة المرور الجديدة', 'confirm_password': 'تأكيد كلمة المرور',
        'change_credentials': 'تغيير بيانات الدخول'
    }

    g.txt = translations_ar if g.lang == 'ar' else translations_en


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- CLI Command to Create Initial User ---
@app.cli.command("create-admin")
def create_admin():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        new_user = User(username='admin')
        new_user.set_password('admin123') 
        db.session.add(new_user)
        db.session.commit()
        print("Admin user created (admin/admin123)")
    else:
        print("Admin user already exists")

# --- Routes ---

@app.route('/')
def home():
    projects = Project.query.all()
    return render_template('index.html', projects=projects)

@app.route('/admin/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'danger')
            
    return render_template('admin/login.html')

@app.route('/admin/dashboard')
@login_required
def dashboard():
    projects = Project.query.all()
    return render_template('admin/dashboard.html', projects=projects)

@app.route('/admin/project/new', methods=['POST'])
@login_required
def new_project():
    title_en = request.form.get('title_en')
    title_ar = request.form.get('title_ar')
    desc_en = request.form.get('desc_en')
    desc_ar = request.form.get('desc_ar')
    tech = request.form.get('technologies')
    link = request.form.get('link')
    
    new_p = Project(
        title_en=title_en, title_ar=title_ar,
        description_en=desc_en, description_ar=desc_ar,
        technologies=tech, link=link
    )
    db.session.add(new_p)
    db.session.commit()
    flash('Project created successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/admin/project/delete/<int:id>', methods=['POST'])
@login_required
def delete_project(id):
    project = Project.query.get_or_404(id)
    db.session.delete(project)
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/admin/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        new_username = request.form.get('new_username')
        old_password = request.form.get('old_password')
        new_password = request.form.get('new_password')
        
        user = current_user
        
        # Verify old password
        if not user.check_password(old_password):
            flash('Incorrect old password.', 'danger')
            return redirect(url_for('settings'))

        # Update username if provided
        if new_username:
            user.username = new_username
            
        # Update password if provided
        if new_password:
             user.set_password(new_password)
             
        db.session.commit()
        flash('Settings updated successfully.', 'success')
        return redirect(url_for('settings'))
        
    return render_template('admin/settings.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Ensure a default admin exists for first run
        if not User.query.filter_by(username='admin').first():
           print("Creating default admin user...")
           u = User(username='admin')
           u.set_password('admin123')
           db.session.add(u)
           db.session.commit()
           
    app.run(debug=True)
