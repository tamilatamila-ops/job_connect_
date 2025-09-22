from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from flask_mysqldb import MySQL
import pymysql
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app, supports_credentials=True)
app.secret_key = 'your_secret_key_here'  # Change this in production

# Database configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_PORT'] = 3306 
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '8778'
app.config['MYSQL_DB'] = 'jobportal'
mysql = MySQL(app)
# File upload config
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'uploads', 'resumes')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

# Helper function to get DB connection
def get_db_connection():
    return pymysql.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD'],
        db=app.config['MYSQL_DB'],
        cursorclass=pymysql.cursors.DictCursor
    )

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- AUTH ---
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role')
    phone = data.get('phone')
    if not all([name, email, password, role]):
        return jsonify({'success': False, 'message': 'Missing fields'}), 400
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT id FROM users WHERE email=%s', (email,))
            if cur.fetchone():
                return jsonify({'success': False, 'message': 'Email already exists'}), 409
            cur.execute('INSERT INTO users (name, email, password, role, phone) VALUES (%s, %s, %s, %s, %s)',
                        (name, email, password, role, phone))
            conn.commit()
        return jsonify({'success': True, 'message': 'Registered successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT id, name, role FROM users WHERE email=%s AND password=%s', (email, password))
            user = cur.fetchone()
            if user:
                session['user_id'] = user['id']
                session['user_role'] = user['role']
                return jsonify({'success': True, 'user': user})
            else:
                return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out'})

# --- JOBS ---
@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM jobs WHERE status = "active"')
            jobs = cur.fetchall()
        return jsonify(jobs)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/jobs/<int:job_id>', methods=['GET'])
def get_job_details(job_id):
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM jobs WHERE id=%s', (job_id,))
            job = cur.fetchone()
        if job:
            return jsonify(job)
        else:
            return jsonify({'success': False, 'message': 'Job not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/jobs/post', methods=['POST'])
def post_job():
    data = request.json
    title = data.get('title')
    description = data.get('description')
    location = data.get('location')
    salary = data.get('salary')
    job_type = data.get('job_type')
    category = data.get('category')
    requirements = data.get('requirements')
    company_id = data.get('company_id')
    if not all([title, description, location, salary, job_type, category, company_id]):
        return jsonify({'success': False, 'message': 'Missing fields'}), 400
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute('INSERT INTO jobs (title, description, location, salary, job_type, category, requirements, company_id, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, "active")',
                        (title, description, location, salary, job_type, category, requirements, company_id))
            conn.commit()
        return jsonify({'success': True, 'message': 'Job posted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

# --- JOB APPLICATION ---
@app.route('/api/jobs/apply', methods=['POST'])
def apply_job():
    job_id = request.form.get('job_id')
    user_id = request.form.get('user_id')
    if 'resume' not in request.files:
        return jsonify({'success': False, 'message': 'No resume uploaded'}), 400
    file = request.files['resume']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Invalid file type'}), 400
    filename = secure_filename(file.filename)
    save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(save_path)
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute('INSERT INTO applications (job_id, user_id, resume_path) VALUES (%s, %s, %s)',
                        (job_id, user_id, filename))
            conn.commit()
        return jsonify({'success': True, 'message': 'Applied successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

# --- COMPANIES ---
@app.route('/api/companies', methods=['GET'])
def get_companies():
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM companies')
            companies = cur.fetchall()
        return jsonify(companies)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

# --- STATS ---
@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT COUNT(*) as jobs FROM jobs WHERE status = "active"')
            jobs = cur.fetchone()['jobs']
            cur.execute('SELECT COUNT(*) as companies FROM companies')
            companies = cur.fetchone()['companies']
            cur.execute('SELECT COUNT(*) as seekers FROM users WHERE role = "seeker"')
            seekers = cur.fetchone()['seekers']
            cur.execute('SELECT COUNT(*) as applications FROM applications')
            applications = cur.fetchone()['applications']
        return jsonify({'jobs': jobs, 'companies': companies, 'seekers': seekers, 'applications': applications})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

# --- ADMIN (example: get all users) ---
@app.route('/api/admin/users', methods=['GET'])
def admin_get_users():
    if session.get('user_role') != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT id, name, email, role, phone, created_at FROM users')
            users = cur.fetchall()
        return jsonify(users)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@app.route('/')
def home():
    return {'message': 'Job Portal Flask API running!'}

if __name__ == '__main__':
    app.run(debug=True)
