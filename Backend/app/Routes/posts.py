from flask import Blueprint, request, jsonify, session
from Backend.Utils.decorator import login_required, get_current_user
from Backend.Utils.validators import validate_post
from Backend.Services.post_services import PostService

posts_bp = Blueprint('posts', __name__)

@posts_bp.route('/posts', methods=['GET'])
def get_posts():
    user = get_current_user()
    include_unapproved = user and user.is_admin
    
    posts = PostService.get_all_posts(include_unapproved=include_unapproved)
    return jsonify([post.to_dict(include_comments=True) for post in posts])

@posts_bp.route('/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    user = get_current_user()
    post = PostService.get_post_by_id(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    # Check if user can view (admin can see unapproved)
    if not post.is_approved and (not user or not user.is_admin):
        return jsonify({'error': 'Post not found'}), 404
    
    return jsonify(post.to_dict(include_comments=True))

@posts_bp.route('/posts', methods=['POST'])
@login_required
def create_post():
    data = request.json
    title = data.get('title', '').strip()
    content = data.get('content', '').strip()
    
    # Validate
    valid, error = validate_post(title, content)
    if not valid:
        return jsonify({'error': error}), 400
    
    # Create post
    user = get_current_user()
    post = PostService.create_post(title, content, user.id)
    
    return jsonify({
        'message': 'Post created',
        'post': post.to_dict()
    })

@posts_bp.route('/posts/<int:post_id>', methods=['PUT'])
@login_required
def update_post(post_id):
    user = get_current_user()
    post = PostService.get_post_by_id(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    # Check authorization
    if post.author_id != user.id and not user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    title = data.get('title', '').strip()
    content = data.get('content', '').strip()
    
    # Validate
    valid, error = validate_post(title, content)
    if not valid:
        return jsonify({'error': error}), 400
    
    # Update
    post = PostService.update_post(post_id, title, content)
    
    return jsonify({
        'message': 'Post updated',
        'post': post.to_dict()
    })

@posts_bp.route('/posts/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post(post_id):
    user = get_current_user()
    post = PostService.get_post_by_id(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    # Check authorization
    if post.author_id != user.id and not user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    
    PostService.delete_post(post_id)
    
    return jsonify({'message': 'Post deleted'})