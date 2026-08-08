// Main Application Controller
class App {
    constructor() {
        this.state = {
            currentUser: null,
            editingPostId: null,
            posts: [],
        };
        this.init();
    }

    async init() {
        // Check if user is logged in
        await this.checkAuth();
        
        // Setup event listeners
        this.setupEventListeners();
        
        // Load posts
        await this.loadPosts();
    }

    async checkAuth() {
        try {
            const user = await Auth.getCurrentUser();
            if (user) {
                this.state.currentUser = user;
            }
        } catch (error) {
            this.state.currentUser = null;
        }
        this.render();
    }

    setupEventListeners() {
        // Auth
        document.getElementById('registerBtn').addEventListener('click', () => this.handleRegister());
        document.getElementById('loginBtn').addEventListener('click', () => this.handleLogin());

        // Posts
        document.getElementById('createPostBtn').addEventListener('click', () => this.handleCreateOrUpdatePost());
        document.getElementById('cancelEditBtn').addEventListener('click', () => this.cancelEdit());

        // Admin tabs
        document.querySelectorAll('.admin-tab').forEach(tab => {
            tab.addEventListener('click', () => this.switchAdminTab(tab.dataset.tab));
        });

        // Enter key shortcuts
        document.getElementById('loginPassword').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleLogin();
        });
        document.getElementById('regPassword').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleRegister();
        });
    }

    // ===== Auth Handlers =====
    async handleRegister() {
        const username = document.getElementById('regUsername').value.trim();
        const password = document.getElementById('regPassword').value.trim();

        if (username.length < 3 || password.length < 3) {
            alert('Username and password must be at least 3 characters');
            return;
        }

        try {
            const data = await Auth.register(username, password);
            this.state.currentUser = data.user;
            document.getElementById('authForms').style.display = 'none';
            this.render();
            this.clearAuthInputs();
        } catch (error) {
            alert(error.message);
        }
    }

    async handleLogin() {
        const username = document.getElementById('loginUsername').value.trim();
        const password = document.getElementById('loginPassword').value.trim();

        if (!username || !password) {
            alert('Please enter username and password');
            return;
        }

        try {
            const data = await Auth.login(username, password);
            this.state.currentUser = data.user;
            document.getElementById('authForms').style.display = 'none';
            this.render();
            this.clearAuthInputs();
        } catch (error) {
            alert(error.message);
        }
    }

    async handleLogout() {
        try {
            await Auth.logout();
            this.state.currentUser = null;
            this.state.editingPostId = null;
            this.render();
        } catch (error) {
            alert(error.message);
        }
    }

    clearAuthInputs() {
        document.getElementById('regUsername').value = '';
        document.getElementById('regPassword').value = '';
        document.getElementById('loginUsername').value = '';
        document.getElementById('loginPassword').value = '';
    }

    // ===== Post Handlers =====
    async handleCreateOrUpdatePost() {
        const title = document.getElementById('postTitle').value.trim();
        const content = document.getElementById('postContent').value.trim();

        if (!title || !content) {
            alert('Please fill in title and content');
            return;
        }

        try {
            if (this.state.editingPostId) {
                await Posts.update(this.state.editingPostId, title, content);
                this.state.editingPostId = null;
                document.getElementById('postFormTitle').textContent = 'Create New Post';
                document.getElementById('cancelEditBtn').style.display = 'none';
            } else {
                await Posts.create(title, content);
            }

            document.getElementById('postTitle').value = '';
            document.getElementById('postContent').value = '';
            document.getElementById('createPostBtn').innerHTML = '<i class="fas fa-paper-plane"></i> Publish';
            await this.loadPosts();
        } catch (error) {
            alert(error.message);
        }
    }

    async handleDeletePost(postId) {
        if (!confirm('Are you sure you want to delete this post?')) return;

        try {
            await Posts.delete(postId);
            await this.loadPosts();
        } catch (error) {
            alert(error.message);
        }
    }

    editPost(postId) {
        const post = this.state.posts.find(p => p.id === postId);
        if (!post) return;

        this.state.editingPostId = postId;
        document.getElementById('postTitle').value = post.title;
        document.getElementById('postContent').value = post.content;
        document.getElementById('postFormTitle').textContent = 'Edit Post';
        document.getElementById('cancelEditBtn').style.display = 'inline-block';
        document.getElementById('createPostBtn').innerHTML = '<i class="fas fa-save"></i> Update';
        document.getElementById('createPostSection').scrollIntoView({ behavior: 'smooth' });
    }

    cancelEdit() {
        this.state.editingPostId = null;
        document.getElementById('postTitle').value = '';
        document.getElementById('postContent').value = '';
        document.getElementById('postFormTitle').textContent = 'Create New Post';
        document.getElementById('cancelEditBtn').style.display = 'none';
        document.getElementById('createPostBtn').innerHTML = '<i class="fas fa-paper-plane"></i> Publish';
    }

    // ===== Comment Handlers =====
    async handleAddComment(postId) {
        const input = document.getElementById(`comment-input-${postId}`);
        const content = input.value.trim();

        if (!content) {
            alert('Please enter a comment');
            return;
        }

        try {
            await Comments.create(postId, content);
            input.value = '';
            await this.loadPosts();
        } catch (error) {
            alert(error.message);
        }
    }

    async handleDeleteComment(commentId, postId) {
        if (!confirm('Delete this comment?')) return;

        try {
            await Comments.delete(commentId);
            await this.loadPosts();
        } catch (error) {
            alert(error.message);
        }
    }

    // ===== Like Handlers =====
    async handleToggleLike(postId) {
        try {
            await Posts.toggleLike(postId);
            await this.loadPosts();
        } catch (error) {
            alert(error.message);
        }
    }

    // ===== Admin Handlers =====
    async handleAdminApprovePost(postId) {
        try {
            await Admin.togglePostApproval(postId);
            await this.loadPosts();
            await this.renderAdmin('posts');
        } catch (error) {
            alert(error.message);
        }
    }

    async handleAdminApproveComment(commentId) {
        try {
            await Admin.toggleCommentApproval(commentId);
            await this.renderAdmin('comments');
        } catch (error) {
            alert(error.message);
        }
    }

    switchAdminTab(tab) {
        document.querySelectorAll('.admin-tab').forEach(t => t.classList.remove('active'));
        document.querySelector(`.admin-tab[data-tab="${tab}"]`).classList.add('active');
        this.renderAdmin(tab);
    }

    // ===== Loading Data =====
    async loadPosts() {
        try {
            this.state.posts = await Posts.getAll();
            this.renderPosts();
        } catch (error) {
            console.error('Failed to load posts:', error);
        }
    }

    // ===== Rendering =====
    render() {
        this.renderAuth();
        this.renderCreatePost();
        this.renderAdmin();
        this.renderPosts();
    }

    renderAuth() {
        const authSection = document.getElementById('authSection');
        const authForms = document.getElementById('authForms');

        if (this.state.currentUser) {
            const user = this.state.currentUser;
            authSection.innerHTML = `
                <span class="badge ${user.is_admin ? 'badge-admin' : ''}">
                    <i class="fas fa-user"></i> ${user.username} ${user.is_admin ? '👑' : ''}
                </span>
                <button class="btn btn-outline btn-sm" id="logoutBtn">
                    <i class="fas fa-sign-out-alt"></i> Logout
                </button>
            `;
            document.getElementById('logoutBtn').addEventListener('click', () => this.handleLogout());
            authForms.style.display = 'none';
        } else {
            authSection.innerHTML = `
                <button class="btn btn-primary" id="showAuthBtn">
                    <i class="fas fa-user-lock"></i> Sign in / Register
                </button>
            `;
            document.getElementById('showAuthBtn').addEventListener('click', () => {
                const forms = document.getElementById('authForms');
                forms.style.display = forms.style.display === 'none' ? 'block' : 'none';
            });
            authForms.style.display = 'block';
        }
    }

    renderCreatePost() {
        const section = document.getElementById('createPostSection');
        const isLoggedIn = !!this.state.currentUser;
        section.style.display = isLoggedIn ? 'block' : 'none';

        if (isLoggedIn && this.state.editingPostId) {
            const editPost = this.state.posts.find(p => p.id === this.state.editingPostId);
            if (editPost && editPost.author_id === this.state.currentUser.id) {
                document.getElementById('postTitle').value = editPost.title;
                document.getElementById('postContent').value = editPost.content;
                document.getElementById('createPostBtn').innerHTML = '<i class="fas fa-save"></i> Update';
                document.getElementById('postFormTitle').textContent = 'Edit Post';
                document.getElementById('cancelEditBtn').style.display = 'inline-block';
            } else {
                this.cancelEdit();
            }
        } else if (!this.state.editingPostId) {
            document.getElementById('postTitle').value = '';
            document.getElementById('postContent').value = '';
            document.getElementById('createPostBtn').innerHTML = '<i class="fas fa-paper-plane"></i> Publish';
            document.getElementById('postFormTitle').textContent = 'Create New Post';
            document.getElementById('cancelEditBtn').style.display = 'none';
        }
    }

    renderPosts() {
        const container = document.getElementById('postList');
        const count = document.getElementById('postCount');

        if (this.state.posts.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="fas fa-feather"></i>
                    <p>No posts yet. Be the first to write something!</p>
                </div>
            `;
            count.textContent = '0 posts';
            return;
        }

        count.textContent = `${this.state.posts.length} posts`;

        container.innerHTML = this.state.posts.map(post => {
            const isOwner = this.state.currentUser && post.author_id === this.state.currentUser.id;
            const isAdmin = this.state.currentUser && this.state.currentUser.is_admin;
            const isUnapproved = !post.is_approved;

            return `
                <div class="post-item ${isUnapproved ? 'unapproved' : ''}">
                    <h3 class="post-title">${post.title}</h3>
                    <div class="post-meta">
                        <span><i class="fas fa-user"></i> ${post.author}</span>
                        <span><i class="far fa-calendar-alt"></i> ${new Date(post.created_at).toLocaleDateString()}</span>
                        <span><i class="far fa-comment"></i> ${post.comments_count} comments</span>
                        <span><i class="far fa-heart"></i> ${post.likes_count} likes</span>
                        ${isUnapproved ? '<span class="badge" style="background:#fef3c7;">⏳ Pending Approval</span>' : ''}
                    </div>
                    <div class="post-content">${post.content}</div>
                    
                    <div class="post-actions">
                        <button class="like-btn ${this.state.currentUser ? '' : 'disabled'}" 
                                onclick="app.handleToggleLike(${post.id})">
                            <i class="fas fa-heart"></i> Like
                        </button>
                        ${(isOwner || isAdmin) ? `
                            <button class="btn btn-sm btn-outline" onclick="app.editPost(${post.id})">
                                <i class="fas fa-edit"></i> Edit
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="app.handleDeletePost(${post.id})">
                                <i class="fas fa-trash"></i> Delete
                            </button>
                        ` : ''}
                        ${isAdmin ? `
                            <button class="btn btn-sm ${post.is_approved ? 'btn-danger' : 'btn-success'}" 
                                    onclick="app.handleAdminApprovePost(${post.id})">
                                ${post.is_approved ? 'Unapprove' : 'Approve'}
                            </button>
                        ` : ''}
                    </div>

                    <!-- Comments -->
                    <div class="comment-section">
                        <h4>Comments (${post.comments ? post.comments.length : 0})</h4>
                        ${post.comments ? post.comments.map(comment => `
                            <div class="comment-box">
                                <div class="meta">
                                    <strong>${comment.author}</strong> · ${new Date(comment.created_at).toLocaleString()}
                                    ${(!comment.is_approved) ? ' <span class="badge">⏳ Pending</span>' : ''}
                                </div>
                                <div class="content">${comment.content}</div>
                                ${(this.state.currentUser && (comment.author_id === this.state.currentUser.id || isAdmin)) ? `
                                    <button class="btn btn-sm btn-danger" onclick="app.handleDeleteComment(${comment.id}, ${post.id})">
                                        <i class="fas fa-trash"></i>
                                    </button>
                                ` : ''}
                                ${(isAdmin && !comment.is_approved) ? `
                                    <button class="btn btn-sm btn-success" onclick="app.handleAdminApproveComment(${comment.id})">
                                        Approve
                                    </button>
                                ` : ''}
                            </div>
                        `).join('') : ''}
                        
                        ${this.state.currentUser ? `
                            <div class="comment-form">
                                <input type="text" id="comment-input-${post.id}" placeholder="Write a comment...">
                                <button class="btn btn-primary btn-sm" onclick="app.handleAddComment(${post.id})">
                                    <i class="fas fa-paper-plane"></i>
                                </button>
                            </div>
                        ` : `<p class="text-muted">Login to comment</p>`}
                    </div>
                </div>
            `;
        }).join('');
    }

    renderAdmin(tab = 'posts') {
        const panel = document.getElementById('adminPanel');
        const isAdmin = this.state.currentUser && this.state.currentUser.is_admin;
        panel.style.display = isAdmin ? 'block' : 'none';

        if (isAdmin) {
            this.renderAdminContent(tab);
        }
    }

    async renderAdminContent(tab) {
        const container = document.getElementById('adminContent');

        try {
            if (tab === 'posts') {
                const posts = await Admin.getPosts();
                container.innerHTML = posts.map(post => `
                    <div class="admin-item">
                        <div class="info">
                            <div class="title">${post.title}</div>
                            <div class="sub">by ${post.author} · ${post.comments_count} comments · ${post.likes_count} likes</div>
                            <div class="sub">Status: ${post.is_approved ? '✅ Approved' : '⛔ Unapproved'}</div>
                        </div>
                        <div>
                            <button class="btn btn-sm ${post.is_approved ? 'btn-danger' : 'btn-success'}" 
                                    onclick="app.handleAdminApprovePost(${post.id})">
                                ${post.is_approved ? 'Unapprove' : 'Approve'}
                            </button>
                        </div>
                    </div>
                `).join('') || '<div class="empty-state"><p>No posts</p></div>';
            } else if (tab === 'comments') {
                const comments = await Admin.getComments();
                container.innerHTML = comments.map(comment => `
                    <div class="admin-item">
                        <div class="info">
                            <div class="title">${comment.content.substring(0, 100)}${comment.content.length > 100 ? '...' : ''}</div>
                            <div class="sub">by ${comment.author} on "${comment.post_title}"</div>
                            <div class="sub">Status: ${comment.is_approved ? '✅ Approved' : '⛔ Unapproved'}</div>
                        </div>
                        <div>
                            <button class="btn btn-sm ${comment.is_approved ? 'btn-danger' : 'btn-success'}" 
                                    onclick="app.handleAdminApproveComment(${comment.id})">
                                ${comment.is_approved ? 'Unapprove' : 'Approve'}
                            </button>
                        </div>
                    </div>
                `).join('') || '<div class="empty-state"><p>No comments</p></div>';
            } else if (tab === 'users') {
                const users = await Admin.getUsers();
                container.innerHTML = users.map(user => `
                    <div class="admin-item">
                        <div class="info">
                            <div class="title">${user.username} ${user.is_admin ? '👑' : ''}</div>
                            <div class="sub">${user.posts_count} posts · ${user.comments_count} comments</div>
                            <div class="sub">Joined: ${new Date(user.created_at).toLocaleDateString()}</div>
                        </div>
                        <div>
                            <span class="badge ${user.is_admin ? 'badge-admin' : ''}">${user.is_admin ? 'Admin' : 'User'}</span>
                        </div>
                    </div>
                `).join('') || '<div class="empty-state"><p>No users</p></div>';
            }
        } catch (error) {
            container.innerHTML = `<p class="text-muted">Error loading admin data: ${error.message}</p>`;
        }
    }
}

// Initialize app
const app = new App();

// Make app globally accessible for onclick handlers
window.app = app;