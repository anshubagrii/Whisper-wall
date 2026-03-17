/* ═══════════════════════════════════════════════════════════════
   WHISPER WALL — Client-Side Interactivity
   ═══════════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {
    initThemeToggle();
    initMobileNav();
    initReactions();
    initCharCounter();
    autoCloseFlash();
});

/* ── Theme Toggle (Dark / Light) ─────────────────────────────── */
function initThemeToggle() {
    const toggle = document.getElementById('theme-toggle');
    if (!toggle) return;

    // Load saved theme
    const saved = localStorage.getItem('ww-theme') || getCookie('ww-theme') || 'dark';
    document.documentElement.setAttribute('data-theme', saved);

    toggle.addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem('ww-theme', next);
        setCookie('ww-theme', next, 365);
    });
}

/* ── Mobile Navigation ───────────────────────────────────────── */
function initMobileNav() {
    const btn = document.getElementById('mobile-toggle');
    const links = document.getElementById('nav-links');
    if (!btn || !links) return;

    btn.addEventListener('click', () => {
        btn.classList.toggle('open');
        links.classList.toggle('open');
    });

    // Close menu when a link is clicked
    links.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            btn.classList.remove('open');
            links.classList.remove('open');
        });
    });
}

/* ── Reaction System (Like / Dislike) ────────────────────────── */
function initReactions() {
    document.querySelectorAll('.reaction-btn:not(:disabled)').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();

            const postId = btn.dataset.postId;
            const type = btn.dataset.type;

            if (!postId || !type) return;

            // Get CSRF token from meta tag
            const csrfMeta = document.querySelector('meta[name="csrf-token"]');
            const csrfToken = csrfMeta ? csrfMeta.getAttribute('content') : getCSRFFromCookie();

            try {
                const res = await fetch(`/react/${postId}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrfToken
                    },
                    body: JSON.stringify({ reaction_type: type })
                });

                if (!res.ok) {
                    if (res.status === 401) {
                        window.location.href = '/login';
                        return;
                    }
                    throw new Error('Reaction failed');
                }

                const data = await res.json();

                // Update counts
                const likesEl = document.getElementById(`likes-${postId}`);
                const dislikesEl = document.getElementById(`dislikes-${postId}`);
                if (likesEl) likesEl.textContent = data.likes;
                if (dislikesEl) dislikesEl.textContent = data.dislikes;

                // Update active states for all buttons of this post
                document.querySelectorAll(`.reaction-btn[data-post-id="${postId}"]`).forEach(b => {
                    b.classList.remove('active');
                    if (data.user_reaction && b.dataset.type === data.user_reaction) {
                        b.classList.add('active');
                    }
                });

                // Pulse animation
                btn.classList.add('pulse');
                setTimeout(() => btn.classList.remove('pulse'), 300);

            } catch (err) {
                console.error('Reaction error:', err);
            }
        });
    });
}

/* ── Character Counter ───────────────────────────────────────── */
function initCharCounter() {
    const textarea = document.getElementById('text');
    const counter = document.getElementById('char-counter');
    if (!textarea || !counter) return;

    const maxLen = 1000;

    function update() {
        const len = textarea.value.length;
        counter.textContent = `${len} / ${maxLen}`;

        if (len > maxLen) {
            counter.style.color = 'var(--danger)';
        } else if (len >= 10) {
            counter.style.color = 'var(--accent)';
        } else {
            counter.style.color = 'var(--text-muted)';
        }
    }

    textarea.addEventListener('input', update);
    update();
}

/* ── Auto-close Flash Messages ───────────────────────────────── */
function autoCloseFlash() {
    const container = document.getElementById('flash-container');
    if (!container) return;

    setTimeout(() => {
        container.querySelectorAll('.flash-msg').forEach((msg, i) => {
            setTimeout(() => {
                msg.style.opacity = '0';
                msg.style.transform = 'translateX(40px)';
                setTimeout(() => msg.remove(), 300);
            }, i * 200);
        });
    }, 5000);
}

/* ── Cookie Helpers ──────────────────────────────────────────── */
function setCookie(name, value, days) {
    const d = new Date();
    d.setTime(d.getTime() + days * 24 * 60 * 60 * 1000);
    document.cookie = `${name}=${value};expires=${d.toUTCString()};path=/;SameSite=Lax`;
}

function getCookie(name) {
    const v = document.cookie.match(`(^|;)\\s*${name}=([^;]*)`);
    return v ? v[2] : '';
}

function getCSRFFromCookie() {
    return getCookie('csrf_token') || '';
}
