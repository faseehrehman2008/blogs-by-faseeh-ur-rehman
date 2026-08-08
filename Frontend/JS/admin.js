class Admin {
    static async getPosts() {
        try {
            const posts = await API.get('/admin/posts');
            return posts;
        } catch (error) {
            throw error;
        }
    }

    static async togglePostApproval(postId) {
        try {
            const data = await API.put(`/admin/posts/${postId}/approve`);
            return data.is_approved;
        } catch (error) {
            throw error;
        }
    }

    static async getComments() {
        try {
            const comments = await API.get('/admin/comments');
            return comments;
        } catch (error) {
            throw error;
        }
    }

    static async toggleCommentApproval(commentId) {
        try {
            const data = await API.put(`/admin/comments/${commentId}/approve`);
            return data.is_approved;
        } catch (error) {
            throw error;
        }
    }

    static async getUsers() {
        try {
            const users = await API.get('/admin/users');
            return users;
        } catch (error) {
            throw error;
        }
    }
}