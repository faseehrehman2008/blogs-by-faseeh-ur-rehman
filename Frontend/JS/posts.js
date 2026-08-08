class Posts {
    static async getAll() {
        try {
            const posts = await API.get('/posts');
            return posts;
        } catch (error) {
            throw error;
        }
    }

    static async getById(postId) {
        try {
            const post = await API.get(`/posts/${postId}`);
            return post;
        } catch (error) {
            throw error;
        }
    }

    static async create(title, content) {
        try {
            const data = await API.post('/posts', { title, content });
            return data.post;
        } catch (error) {
            throw error;
        }
    }

    static async update(postId, title, content) {
        try {
            const data = await API.put(`/posts/${postId}`, { title, content });
            return data.post;
        } catch (error) {
            throw error;
        }
    }

    static async delete(postId) {
        try {
            await API.delete(`/posts/${postId}`);
        } catch (error) {
            throw error;
        }
    }

    static async toggleLike(postId) {
        try {
            const data = await API.post(`/posts/${postId}/like`);
            return data.liked;
        } catch (error) {
            throw error;
        }
    }
}