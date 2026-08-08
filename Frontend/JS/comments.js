class Comments {
    static async getByPost(postId) {
        try {
            const comments = await API.get(`/posts/${postId}/comments`);
            return comments;
        } catch (error) {
            throw error;
        }
    }

    static async create(postId, content) {
        try {
            const data = await API.post(`/posts/${postId}/comments`, { content });
            return data.comment;
        } catch (error) {
            throw error;
        }
    }

    static async delete(commentId) {
        try {
            await API.delete(`/comments/${commentId}`);
        } catch (error) {
            throw error;
        }
    }
}