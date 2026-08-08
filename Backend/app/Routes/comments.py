from flask import Blueprint, request, jsonify, session
from Backend.Utils.decorator import login_required, get_current_user
from Backend.Utils.validators import validate_comment
from Backend.Services.post_services import PostService

comments_bp = Blueprint('comments', __name__)

@comments_bp.route('/posts/<int:post_id>/comments', methods=['GET'])
def get_comments(post_id):
    post = PostService.get_post_by_id(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    # Only return approved comments for non-admin users
    user = get_current_user()
    if user and user.is_admin:
        comments = post.comments.order_by(comments.created_at.asc()).all()
    else:
        comments = post.comments.filter_by(is_approved=True).order_by(comments.created_at.asc()).all()
    
    return jsonify([comment.to_dict() for comment in comments])

@comments_bp.route('/posts/<int:post_id>/comments', methods=['POST'])
@login_required
def add_comment(post_id):
    data = request.json
    content = data.get('content', '').strip()
    
    # Validate
    valid, error = validate_comment(content)
    if not valid:
        return jsonify({'error': error}), 400
    
    # Check if post exists
    post = PostService.get_post_by_id(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    # Add comment
    user = get_current_user()
    comment = PostService.add_comment(post_id, content, user.id)
    
    return jsonify({
        'message': 'Comment added',
        'comment': comment.to_dict()
    })

@comments_bp.route('/comments/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(comment_id):
    user = get_current_user()
    comment = comments_bp.query.get(comment_id)
    
    if not comment:
        return jsonify({'error': 'Comment not found'}), 404
    
    # Check authorization
    if comment.author_id != user.id and not user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    PostService.delete_comment(comment_id)
    
    return jsonify({'message': 'Comment deleted'})