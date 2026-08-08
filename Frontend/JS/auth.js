class Auth {
    static async register(username, password) {
        try {
            const data = await API.post('/register', { username, password });
            return data;
        } catch (error) {
            throw error;
        }
    }

    static async login(username, password) {
        try {
            const data = await API.post('/login', { username, password });
            return data;
        } catch (error) {
            throw error;
        }
    }

    static async logout() {
        try {
            await API.post('/logout');
        } catch (error) {
            throw error;
        }
    }

    static async getCurrentUser() {
        try {
            const data = await API.get('/current_user');
            return data;
        } catch (error) {
            return null;
        }
    }
}