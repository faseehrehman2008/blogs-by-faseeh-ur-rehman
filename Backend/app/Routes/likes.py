from flask import Blueprint, request, jsonify, session
from Backend.Utils.decorator import login_required, get_current_user
from Backend.Services.post_services import PostService

likes_bp = Blueprint('likes', __name__)

@likes_bp.route('/posts/<int:post_id>/like', methods=['POST'])
@login_required
def toggle_like(post_id):
    post = PostService.get_post_by_id(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    user = get_current_user()
    is_liked = PostService.toggle_like(post_id, user.id)
    
    return jsonify({
        'message': 'Like toggled',
        'liked': is_liked
    })

@likes_bp.route('/posts/<int:post_id>/likes_count', methods=['GET'])
def get_likes_count(post_id):
    post = PostService.get_post_by_id(post_id)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    return jsonify({'likes_count': post.likes.count()})