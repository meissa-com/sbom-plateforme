import axios from 'axios';

const apiClient = axios.create({
    baseURL: 'http://localhost:8000/api', // Direct absolute URL to avoid proxy issues in demo
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor for API calls
apiClient.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

export default {
    // Auth
    login(username, password) {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);
        return apiClient.post('/auth/login/access-token', formData, {
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
        });
    },

    // Dashboard
    getStats() {
        return apiClient.get('/dashboard/stats');
    },

    // Scan
    scanTarget(formData) {
        return apiClient.post('/scan/', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
    },

    getHistory(limit = 10) {
        return apiClient.get(`/scan/history?limit=${limit}`);
    },

    getScan(id) {
        return apiClient.get(`/scan/${id}`);
    },

    // Policies
    getPolicies() {
        return apiClient.get('/policies/');
    },

    updatePolicy(id, updates) {
        return apiClient.put(`/policies/${id}`, updates);
    },

    createPolicy(policy) {
        return apiClient.post('/policies/', policy);
    },

    deletePolicy(id) {
        return apiClient.delete(`/policies/${id}`);
    },

    // Upload
    uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);
        return apiClient.post('/upload/file', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
    },

    uploadDirectory(files) {
        const formData = new FormData();
        files.forEach(file => {
            formData.append('files', file);
        });
        return apiClient.post('/upload/directory', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
    },

    // Health
    getHealth() {
        return apiClient.get('/health');
    },

    // Simulation
    simulateAttack() {
        return apiClient.post('/simulation/supply-chain-attack');
    }
};
