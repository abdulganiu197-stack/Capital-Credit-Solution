from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mail import Mail, Message
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import sys

app = Flask(__name__)
app.config['SECRET_KEY'] = 'msi_secret_12345'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///msi_credit.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Load mail config from instance/mail_config.py
try:
    app.config.from_pyfile('instance/mail_config.py')
except Exception as e:
    print(f"⚠️ Failed to load mail config: {e}")
    # Set defaults for debugging
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = 'capitacreditsolution@gmail.com'
    app.config['MAIL_PASSWORD'] = 'hndfpriwetvazxza'
    app.config['MAIL_DEFAULT_SENDER'] = 'capitacreditsolution@gmail.com'
    app.config['NOTIFY_EMAIL'] = 'capitacreditsolution@gmail.com'

# Debug: Print mail configuration
print("=" * 60)
print("MAIL CONFIGURATION STATUS:")
print(f"MAIL_SERVER: {app.config.get('MAIL_SERVER')}")
print(f"MAIL_PORT: {app.config.get('MAIL_PORT')}")
print(f"MAIL_USE_TLS: {app.config.get('MAIL_USE_TLS')}")
print(f"MAIL_USERNAME: {app.config.get('MAIL_USERNAME')}")
print(f"MAIL_DEFAULT_SENDER: {app.config.get('MAIL_DEFAULT_SENDER')}")
print(f"NOTIFY_EMAIL: {app.config.get('NOTIFY_EMAIL')}")
print("=" * 60)

db = SQLAlchemy(app)
mail = Mail(app)

# Verify mail is initialized
print(f"Flask-Mail initialized: {mail}")
sys.stdout.flush()

# Login Management
login_manager = LoginManager()
login_manager.login_view = 'admin_login'
login_manager.init_app(app)

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(200), nullable=True)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- ROUTES ---

@app.route('/')
def index():
    posts = Post.query.order_by(Post.date_posted.desc()).limit(3).all()
    return render_template('index.html', posts=posts)

# Test email endpoint (for debugging - remove in production)
@app.route('/test-email')
def test_email():
    print("\n" + "="*60)
    print("TEST EMAIL ENDPOINT CALLED")
    print(f"NOTIFY_EMAIL: {app.config.get('NOTIFY_EMAIL')}")
    print(f"MAIL_USERNAME: {app.config.get('MAIL_USERNAME')}")
    print("="*60)
    
    try:
        msg = Message(
            subject='Test Email from Capital Credit Solution',
            recipients=[app.config.get('NOTIFY_EMAIL')],
            body='This is a test email to verify your email configuration is working correctly.'
        )
        print(f"Message created: {msg}")
        print(f"Sending email to: {msg.recipients}")
        mail.send(msg)
        print("✅ TEST EMAIL SENT SUCCESSFULLY!")
        sys.stdout.flush()
        return 'Test email sent successfully! Check your inbox at: ' + app.config.get('NOTIFY_EMAIL')
    except Exception as e:
        error_msg = f'❌ Error sending test email: {str(e)}'
        print(error_msg)
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        return error_msg

# How It Works page
@app.route('/how-it-works')
def how_it_works():
    return render_template('how-it-works.html')

@app.route('/inquiry', methods=['GET', 'POST'])
def inquiry():
    if request.method == 'POST':
        print("\n" + "="*60)
        print("INQUIRY FORM SUBMITTED")
        form_data = request.form.to_dict(flat=True)
        body = f"""
        New Inquiry Submitted:\n\n
        Name: {form_data.get('fullName','')}
        Email: {form_data.get('email','')}
        Phone: {form_data.get('phone','')}
        Reason: {form_data.get('reason','')}
        Message: {form_data.get('message','')}
        """
        try:
            print(f"Creating message...")
            msg = Message(
                subject='New Inquiry Received',
                recipients=[app.config.get('NOTIFY_EMAIL')],
                body=body
            )
            print(f"Sending to: {msg.recipients}")
            mail.send(msg)
            print('✅ INQUIRY EMAIL SENT SUCCESSFULLY!')
            print("="*60)
            sys.stdout.flush()
        except Exception as e:
            print(f'❌ INQUIRY MAIL SEND FAILED: {str(e)}')
            import traceback
            traceback.print_exc()
            print("="*60)
            sys.stdout.flush()
        return render_template('inquiry_submitted.html')
    return render_template('inquiry.html')

@app.route('/services')
def services(): return render_template('services.html')

@app.route('/about')
def about(): return render_template('about.html')

@app.route('/blog')
def blog():
    posts = Post.query.order_by(Post.date_posted.desc()).all()
    return render_template('blog.html', posts=posts)

@app.route('/blog/<int:id>')
def view_post(id):
    post = Post.query.get_or_404(id)
    return render_template('post.html', post=post)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        print("\n" + "="*60)
        print("CONTACT FORM SUBMITTED")
        form_data = request.form.to_dict(flat=True)
        body = f"""
        New Contact Form Submission:\n\n
        Name: {form_data.get('fullName','')}
        Email: {form_data.get('email','')}
        Phone: {form_data.get('phone','')}
        State: {form_data.get('state','')}
        Credit Issues: {request.form.getlist('creditIssues')}
        Credit Score Range: {form_data.get('creditRange','')}
        Goals: {request.form.getlist('goals')}
        Timeline: {form_data.get('howSoon','')}
        Message: {form_data.get('message','')}
        """
        try:
            print(f"Creating message...")
            msg = Message(
                subject='New Contact Form Submission',
                recipients=[app.config.get('NOTIFY_EMAIL')],
                body=body
            )
            print(f"Sending to: {msg.recipients}")
            mail.send(msg)
            print('✅ CONTACT EMAIL SENT SUCCESSFULLY!')
            flash('Message sent! Our experts will contact you shortly.', 'success')
            print("="*60)
            sys.stdout.flush()
        except Exception as e:
            print(f'❌ CONTACT MAIL SEND FAILED: {str(e)}')
            import traceback
            traceback.print_exc()
            print("="*60)
            flash('Error sending message. Please try again.', 'danger')
            sys.stdout.flush()
        return redirect(url_for('contact'))
    return render_template('contact.html')

@app.route('/consultation', methods=['GET', 'POST'])
def consultation():
    if request.method == 'POST':
        print("\n" + "="*60)
        print("CONSULTATION FORM SUBMITTED")
        # Gather form data
        form_data = request.form.to_dict(flat=True)
        credit_issues = request.form.getlist('creditIssues')
        goals = request.form.getlist('goals')
        
        # Compose email body
        body = f"""
        New Credit Analysis Request Submitted:\n\n
        Name: {form_data.get('fullName','')}
        Email: {form_data.get('email','')}
        Phone: {form_data.get('phone','')}
        State: {form_data.get('state','')}
        Credit Issues: {', '.join(credit_issues) if credit_issues else 'Not specified'}
        Credit Range: {form_data.get('creditRange','')}
        Goals: {', '.join(goals) if goals else 'Not specified'}
        Timeline: {form_data.get('howSoon','')}
        """
        try:
            print(f"Creating message...")
            msg = Message(
                subject='New Credit Analysis Request',
                recipients=[app.config.get('NOTIFY_EMAIL')],
                body=body
            )
            print(f"Sending to: {msg.recipients}")
            mail.send(msg)
            print('✅ CONSULTATION EMAIL SENT SUCCESSFULLY!')
            print("="*60)
            sys.stdout.flush()
        except Exception as e:
            print(f'❌ CONSULTATION MAIL SEND FAILED: {str(e)}')
            import traceback
            traceback.print_exc()
            print("="*60)
            sys.stdout.flush()
        return render_template('consultation_submitted.html')
    return render_template('consultation.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user and check_password_hash(user.password, request.form.get('password')):
            login_user(user)
            return redirect(url_for('admin_dashboard'))
        flash('Invalid Credentials', 'danger')
    return render_template('admin_login.html')

@app.route('/admin', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filename = f"{int(datetime.utcnow().timestamp())}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_filename = filename
        new_post = Post(title=title, content=content, image=image_filename)
        db.session.add(new_post)
        db.session.commit()
        flash('Post Published!', 'success')
    posts = Post.query.order_by(Post.date_posted.desc()).all()
    return render_template('dashboard.html', posts=posts)

@app.route('/admin/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_post(id):
    post = Post.query.get_or_404(id)
    if request.method == 'POST':
        post.title = request.form.get('title')
        post.content = request.form.get('content')
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filename = f"{int(datetime.utcnow().timestamp())}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                post.image = filename
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('edit_post.html', post=post)

@app.route('/admin/delete/<int:id>')
@login_required
def delete_post(id):
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            db.session.add(User(username='admin', password=generate_password_hash('admin123')))
            db.session.commit()
    app.run(debug=True)