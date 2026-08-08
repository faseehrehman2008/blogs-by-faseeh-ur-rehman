from app.models import Post, Comment, Like, db

class PostService:
    @staticmethod
    def get_all_posts(include_unapproved=False):
        if include_unapproved:
            return Post.query.order_by(Post.created_at.desc()).all()
        return Post.query.filter_by(is_approved=True).order_by(Post.created_at.desc()).all()
    
    @staticmethod
    def get_post_by_id(post_id):
        return Post.query.get(post_id)
    
    @staticmethod
    def create_post(title, content, author_id):
        post = Post(title=title, content=content, author_id=author_id)
        db.session.add(post)
        db.session.commit()
        return post
    
    @staticmethod
    def update_post(post_id, title=None, content=None):
        post = Post.query.get(post_id)
        if not post:
            return None
        
        if title is not None:
            post.title = title
        if content is not None:
            post.content = content
        
        db.session.commit()
        return post
    
    @staticmethod
    def delete_post(post_id):
        post = Post.query.get(post_id)
        if post:
            db.session.delete(post)
            db.session.commit()
            return True
        return False
    
    @staticmethod
    def toggle_approval(post_id):
        post = Post.query.get(post_id)
        if post:
            post.is_approved = not post.is_approved
            db.session.commit()
            return post.is_approved
        return None
    
    @staticmethod
    def add_comment(post_id, content, author_id):
        comment = Comment(content=content, post_id=post_id, author_id=author_id)
        db.session.add(comment)
        db.session.commit()
        return comment
    
    @staticmethod
    def delete_comment(comment_id):
        comment = Comment.query.get(comment_id)
        if comment:
            db.session.delete(comment)
            db.session.commit()
            return True
        return False
    
    @staticmethod
    def toggle_comment_approval(comment_id):
        comment = Comment.query.get(comment_id)
        if comment:
            comment.is_approved = not comment.is_approved
            db.session.commit()
            return comment.is_approved
        return None
    
    @staticmethod
    def toggle_like(post_id, user_id):
        like = Like.query.filter_by(post_id=post_id, user_id=user_id).first()
        if like:
            db.session.delete(like)
            db.session.commit()
            return False  # Unlike
        else:
            like = Like(post_id=post_id, user_id=user_id)
            db.session.add(like)
            db.session.commit()
            return True  # Like