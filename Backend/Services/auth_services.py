from app.models import User, db

class AuthService:
    @staticmethod
    def register_user(username, password):
        # Check if user exists
        if User.query.filter_by(username=username).first():
            return None, 'Username already exists'
        
        # First user becomes admin
        is_admin = User.query.count() == 0
        
        user = User(username=username, password=password, is_admin=is_admin)
        db.session.add(user)
        db.session.commit()
        
        return user, None
    
    @staticmethod
    def login_user(username, password):
        user = User.query.filter_by(username=username, password=password).first()
        if not user:
            return None, 'Invalid credentials'
        return user, None
    
    @staticmethod
    def get_user_by_id(user_id):
        return User.query.get(user_id)