from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
CORS(app, supports_credentials=True)

db = SQLAlchemy(app)

# ---------- Models ----------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    posts = db.relationship('Post', backref='author', lazy=True)
    comments = db.relationship('Comment', backref='author', lazy=True)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_approved = db.Column(db.Boolean, default=True)
    comments = db.relationship('Comment', backref='post', lazy=True, cascade='all, delete-orphan')
    likes = db.relationship('Like', backref='post', lazy=True, cascade='all, delete-orphan')

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    is_approved = db.Column(db.Boolean, default=True)

class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    __table_args__ = (db.UniqueConstraint('user_id', 'post_id'),)

# ---------- Decorators ----------
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401
        user = User.query.get(session['user_id'])
        if not user or not user.is_admin:
            return jsonify({'error': 'Admin required'}), 403
        return f(*args, **kwargs)
    return decorated

# ---------- Routes ----------
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    if not username or not password or len(username) < 3 or len(password) < 3:
        return jsonify({'error': 'Invalid credentials'}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'User exists'}), 400
    is_admin = User.query.count() == 0
    user = User(username=username, password=password, is_admin=is_admin)
    db.session.add(user)
    db.session.commit()
    session['user_id'] = user.id
    session['username'] = user.username
    session['is_admin'] = user.is_admin
    return jsonify({'message': 'Registered', 'user': {'id': user.id, 'username': user.username, 'is_admin': user.is_admin}})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data.get('username'), password=data.get('password')).first()
    if not user:
        return jsonify({'error': 'Invalid credentials'}), 401
    session['user_id'] = user.id
    session['username'] = user.username
    session['is_admin'] = user.is_admin
    return jsonify({'message': 'Logged in', 'user': {'id': user.id, 'username': user.username, 'is_admin': user.is_admin}})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out'})

@app.route('/api/current_user', methods=['GET'])
def current_user():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user:
            return jsonify({'id': user.id, 'username': user.username, 'is_admin': user.is_admin})
    return jsonify({'error': 'Not logged in'}), 401

@app.route('/api/posts', methods=['GET'])
def get_posts():
    user = User.query.get(session.get('user_id')) if 'user_id' in session else None
    if user and user.is_admin:
        posts = Post.query.order_by(Post.created_at.desc()).all()
    else:
        posts = Post.query.filter_by(is_approved=True).order_by(Post.created_at.desc()).all()
    return jsonify([{
        'id': p.id,
        'title': p.title,
        'content': p.content,
        'created_at': p.created_at.isoformat(),
        'author': p.author.username,
        'author_id': p.author_id,
        'likes_count': len(p.likes),
        'comments_count': len(p.comments),
        'is_approved': p.is_approved,
        'comments': [{'id': c.id, 'content': c.content, 'created_at': c.created_at.isoformat(), 'author': c.author.username, 'author_id': c.author_id, 'is_approved': c.is_approved} for c in p.comments if c.is_approved or (user and user.is_admin)]
    } for p in posts])

@app.route('/api/posts', methods=['POST'])
@login_required
def create_post():
    data = request.json
    title = data.get('title')
    content = data.get('content')
    if not title or not content:
        return jsonify({'error': 'Title and content required'}), 400
    post = Post(title=title, content=content, author_id=session['user_id'])
    db.session.add(post)
    db.session.commit()
    return jsonify({'message': 'Post created', 'post': {'id': post.id, 'title': post.title, 'content': post.content}})

@app.route('/api/posts/<int:post_id>', methods=['PUT'])
@login_required
def update_post(post_id):
    post = Post.query.get_or_404(post_id)
    user = User.query.get(session['user_id'])
    if post.author_id != session['user_id'] and not user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    data = request.json
    if 'title' in data:
        post.title = data['title']
    if 'content' in data:
        post.content = data['content']
    db.session.commit()
    return jsonify({'message': 'Post updated'})

@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    user = User.query.get(session['user_id'])
    if post.author_id != session['user_id'] and not user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    db.session.delete(post)
    db.session.commit()
    return jsonify({'message': 'Post deleted'})

@app.route('/api/posts/<int:post_id>/comments', methods=['POST'])
@login_required
def add_comment(post_id):
    data = request.json
    content = data.get('content')
    if not content:
        return jsonify({'error': 'Comment required'}), 400
    comment = Comment(content=content, author_id=session['user_id'], post_id=post_id)
    db.session.add(comment)
    db.session.commit()
    return jsonify({'message': 'Comment added'})

@app.route('/api/comments/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    user = User.query.get(session['user_id'])
    if comment.author_id != session['user_id'] and not user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    db.session.delete(comment)
    db.session.commit()
    return jsonify({'message': 'Comment deleted'})

@app.route('/api/posts/<int:post_id>/like', methods=['POST'])
@login_required
def toggle_like(post_id):
    like = Like.query.filter_by(user_id=session['user_id'], post_id=post_id).first()
    if like:
        db.session.delete(like)
    else:
        like = Like(user_id=session['user_id'], post_id=post_id)
        db.session.add(like)
    db.session.commit()
    return jsonify({'liked': like is None})

@app.route('/api/admin/posts/<int:post_id>/approve', methods=['PUT'])
@admin_required
def approve_post(post_id):
    post = Post.query.get_or_404(post_id)
    post.is_approved = not post.is_approved
    db.session.commit()
    return jsonify({'message': 'Toggled', 'is_approved': post.is_approved})

@app.route('/api/admin/comments/<int:comment_id>/approve', methods=['PUT'])
@admin_required
def approve_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    comment.is_approved = not comment.is_approved
    db.session.commit()
    return jsonify({'message': 'Toggled', 'is_approved': comment.is_approved})

# ---------- Init ----------
with app.app_context():
    db.create_all()
    if User.query.count() == 0:
        admin = User(username='admin', password='admin', is_admin=True)
        db.session.add(admin)
        db.session.commit()
        print("Admin created: admin/admin")

if __name__ == '__main__':
    app.run(debug=True, port=5000)