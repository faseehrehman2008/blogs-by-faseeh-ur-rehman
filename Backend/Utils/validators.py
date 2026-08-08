def validate_username(username):
    if not username or len(username) < 3:
        return False, 'Username must be at least 3 characters'
    if not username.isalnum() and '_' not in username:
        return False, 'Username can only contain letters, numbers, and underscores'
    return True, None

def validate_password(password):
    if not password or len(password) < 3:
        return False, 'Password must be at least 3 characters'
    return True, None

def validate_post(title, content):
    if not title or len(title.strip()) == 0:
        return False, 'Title is required'
    if not content or len(content.strip()) == 0:
        return False, 'Content is required'
    if len(title) > 200:
        return False, 'Title must be less than 200 characters'
    return True, None

def validate_comment(content):
    if not content or len(content.strip()) == 0:
        return False, 'Comment content is required'
    return True, None