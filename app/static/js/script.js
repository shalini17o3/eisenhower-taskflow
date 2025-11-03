// ==============================
// Toast notification system
// ==============================
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) return;
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle'}"></i>
        <span>${message}</span>
    `;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 5000);
}

// ==============================
// Cookie helper
// ==============================
function getCookie(name) {
    const cookie = document.cookie
        .split('; ')
        .find(row => row.startsWith(name + '='));
    return cookie ? decodeURIComponent(cookie.split('=')[1]) : null;
}

// ==============================
// Secure fetch wrapper (Universal)
// ==============================
async function secureFetch(url, options = {}) {
    const method = (options.method || 'GET').toUpperCase();
    const csrfToken = getCookie('csrf_access_token');

    const headers = { ...(options.headers || {}) };

    if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) {
        headers['X-CSRF-TOKEN'] = csrfToken || '';
    }

    if (options.body && !headers['Content-Type']) {
        headers['Content-Type'] = 'application/json';
    }

    let response, data = {};

    try {
        response = await fetch(url, {
            ...options,
            method,
            headers,
            credentials: 'include'
        });
    } catch (networkError) {
        console.error('Network error:', networkError);
        showToast('Network error: unable to reach the server. Please check your connection.', 'error');
        // Return a fake response-like object to prevent breaking the app
        return new Proxy(new Response(null, { status: 0, statusText: 'Network Error' }), {
            get(target, prop) {
                if (prop === 'data') return {};
                return Reflect.get(target, prop);
            }
        });
    }

    try {
        data = await response.json();
    } catch (_) {}

    if (data.message) showToast(data.message, 'success');
    if (data.error) showToast(data.error, 'error');

    const hybrid = new Proxy(response, {
        get(target, prop) {
            if (prop === 'data') return data;
            return Reflect.get(target, prop);
        }
    });

    return hybrid;
}

// ==============================
// Handle form submissions
// ==============================
function handleFormSubmit(formId, successCallback) {
    const form = document.getElementById(formId);
    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;

        try {
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
            submitBtn.disabled = true;

            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            const res = await secureFetch(form.action, {
                method: 'POST',
                body: JSON.stringify(data)
            });

            if (res.ok) {
                showToast(res.data?.message || 'Success', 'success');
                if (successCallback) successCallback(res.data);
                if (res.data?.redirect) {
                    setTimeout(() => (window.location.href = res.data.redirect), 1000);
                }
            } else {
                showToast(res.data?.error || 'Request failed', 'error');
            }
        } catch (error) {
            console.error(error);
            showToast('An error occurred. Please try again.', 'error');
        } finally {
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        }
    });
}

// ==============================
// Auth / Logout
// ==============================
async function logout() {
    try {
        const res = await secureFetch('/auth/logout', { method: 'POST' });
        if (res.ok) {
            showToast(res.data?.message || 'Logged out', 'success');
            setTimeout(() => (window.location.href = '/auth/login'), 1000);
        } else {
            showToast(res.data?.error || 'Logout failed', 'error');
        }
    } catch (error) {
        showToast('Logout failed', 'error');
    }
}

// ==============================
// Task management (dashboard)
// ==============================
async function completeTask(taskId) {
    try {
        const res = await secureFetch(`/tasks/${taskId}/complete`, { method: 'POST' });
        if (res.ok) {
            showToast(res.data?.message || 'Task completed!', 'success');
            setTimeout(() => window.location.reload(), 1500);
        } else {
            showToast(res.data?.error || 'Failed to complete task', 'error');
        }
    } catch (error) {
        console.error(error);
        showToast('Network error: unable to complete task. Please try again.', 'error');
    }
}

async function deleteTask(taskId) {
    if (!confirm('Are you sure you want to delete this task?')) return;

    try {
        const res = await secureFetch(`/tasks/${taskId}/delete`, { method: 'DELETE' });
        if (res.ok) {
            showToast(res.data?.message || 'Task deleted!', 'success');
            setTimeout(() => window.location.reload(), 1500);
        } else {
            showToast(res.data?.error || 'Failed to delete task', 'error');
        }
    } catch (error) {
        console.error(error);
        showToast('Network error: unable to delete task. Please check your connection.', 'error');
    }
}

// ==============================
// Eisenhower Matrix selection (task creation form)
// ==============================
function setupMatrixSelection() {
    const quadrants = document.querySelectorAll('.matrix-quadrant');
    const urgencyInput = document.getElementById('urgency');
    const importanceInput = document.getElementById('importance');

    quadrants.forEach(quadrant => {
        quadrant.addEventListener('click', () => {
            quadrants.forEach(q => q.classList.remove('selected'));
            quadrant.classList.add('selected');

            const [urgency, importance] = quadrant.dataset.matrix.split('-');
            urgencyInput.value = urgency;
            importanceInput.value = importance;
        });
    });
}

// ==============================
// DOM Ready Init
// ==============================
document.addEventListener('DOMContentLoaded', function () {
    handleFormSubmit('login-form');
    handleFormSubmit('register-form');
    handleFormSubmit('task-form', () => {
        document.getElementById('task-form').reset();
    });
    handleFormSubmit('profile-form');
    setupMatrixSelection();
});

// ==============================
// Export globals
// ==============================
window.secureFetch = secureFetch;
window.logout = logout;
window.completeTask = completeTask;
window.deleteTask = deleteTask;
window.showToast = showToast;
