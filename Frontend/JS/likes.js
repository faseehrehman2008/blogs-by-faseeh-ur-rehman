class Likes {
    static async toggle(postId) {
        try {
            const data = await API.post(`/posts/${postId}/like`);
            return data.liked;
        } catch (error) {
            throw error;
        }
    }

    static async getCount(postId) {
        try {
            const data = await API.get(`/posts/${postId}/likes_count`);
            return data.likes_count;
        } catch (error) {
            throw error;
        }
    }
}