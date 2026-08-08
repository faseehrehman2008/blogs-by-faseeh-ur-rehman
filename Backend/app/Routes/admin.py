from flask import Blueprint, jsonify, session
from Backend.Utils.decorator import admin_required
from app.models import Post, Comment, User
from Backend.Services.post_services import PostService

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/posts', methods=['GET'])
@admin_required
def admin_get_posts():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return jsonify([post.to_dict(include_comments=False) for post in posts])

@admin_bp.route('/posts/<int:post_id>/approve', methods=['PUT'])
@admin_required
def admin_approve_post(post_id):
    is_approved = PostService.toggle_approval(post_id)
    if is_approved is None:
        return jsonify({'error': 'Post not found'}), 404
    
    return jsonify({
        'message': f"Post {'approved' if is_approved else 'unapproved'}",
        'is_approved': is_approved
    })

@admin_bp.route('/comments', methods=['GET'])
@admin_required
def admin_get_comments():
    comments = Comment.query.order_by(Comment.created_at.desc()).all()
    return jsonify([{
        'id': c.id,
        'content': c.content,
        'author': c.author.username,
        'post_id': c.post_id,
        'post_title': c.post.title,
        'created_at': c.created_at.isoformat(),
        'is_approved': c.is_approved
    } for c in comments])

@admin_bp.route('/comments/<int:comment_id>/approve', methods=['PUT'])
@admin_required
def admin_approve_comment(comment_id):
    is_approved = PostService.toggle_comment_approval(comment_id)
    if is_approved is None:
        return jsonify({'error': 'Comment not found'}), 404
    
    return jsonify({
        'message': f"Comment {'approved' if is_approved else 'unapproved'}",
        'is_approved': is_approved
    })

@admin_bp.route('/users', methods=['GET'])
@admin_required
def admin_get_users():
    users = User.query.all()
    return jsonify([{
        'id': u.id,
        'username': u.username,
        'is_admin': u.is_admin,
        'posts_count': u.posts.count(),
        'comments_count': u.comments.count(),
        'created_at': u.created_at.isoformat()
    } for u in users])