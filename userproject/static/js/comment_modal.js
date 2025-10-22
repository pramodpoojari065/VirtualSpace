// Instagram-style comment modal chat logic
// Assumes axios and Bootstrap 5 are loaded

document.addEventListener('DOMContentLoaded', function () {
    const postId = window.location.pathname.split('/').filter(Boolean).pop();
    const openModalBtn = document.getElementById('openCommentModal');
    const modal = new bootstrap.Modal(document.getElementById('commentModal'));
    const commentsList = document.getElementById('modal-comments-list');
    const addCommentForm = document.getElementById('modal-add-comment-form');
    const newCommentContent = document.getElementById('modal-new-comment-content');

    // Open modal and fetch comments
    openModalBtn.addEventListener('click', function () {
        modal.show();
        fetchComments();
    });

    // Fetch and render all comments
    function fetchComments() {
        axios.get(`/get_comments/?post_id=${postId}`)
            .then(res => renderComments(res.data))
            .catch(() => { commentsList.innerHTML = '<div class="text-danger">Failed to load comments.</div>'; });
    }

    // Render comments and replies in chat style
    function renderComments(data) {
        // Update the comment count beside the comment icon
        const countSpan = document.getElementById('modal-comment-count');
        if (countSpan) {
            countSpan.textContent = ' ' + data.total_count;
            countSpan.style.color = '#111';
        }
        let html = '';
        data.comments.forEach(comment => {
            html += `<div class="d-flex mb-3 align-items-start">
                <div class="comment-bubble flex-grow-1">
                    <div class="d-flex align-items-center mb-1">
                        <b style="font-size:1.1rem;">${escapeHtml(comment.user)}</b>
                        <span class="timestamp ms-2">${comment.date}</span>
                        ${comment.can_delete ? `<button class="btn btn-link btn-sm text-danger delete-comment-btn ms-2" data-id="${comment.id}" style="font-size:0.8rem;padding:0 0.25rem;line-height:1;">Delete</button>` : ''}
                    </div>
                    <div style="font-size:1.08rem;">${escapeHtml(comment.content)}</div>
                    <div class="d-flex gap-2 mt-1">
                        <button class="btn btn-link btn-sm text-primary reply-btn" data-id="${comment.id}" style="font-size:0.8rem;padding:0 0.25rem;line-height:1;">Reply</button>
                    </div>
                    <div class="replies ms-4 mt-2">`;
            comment.replies.forEach(reply => {
                html += `<div class="d-flex mt-2 align-items-start">
                    <div class="reply-bubble flex-grow-1">
                        <div class="d-flex align-items-center mb-1">
                            <b style="font-size:1.05rem;">${escapeHtml(reply.user)}</b>
                            <span class="timestamp ms-2">${reply.date}</span>
                            ${reply.can_delete ? `<button class="btn btn-link btn-sm text-danger delete-reply-btn ms-2" data-id="${reply.id}" style="font-size:0.8rem;padding:0 0.25rem;line-height:1;">Delete</button>` : ''}
                        </div>
                        <div style="font-size:1.01rem;">${escapeHtml(reply.content)}</div>
                    </div>
                </div>`;
            });
            html += `</div>
                    <form class="reply-form mt-2 d-none" data-id="${comment.id}">
                        <div class="input-group">
                            <textarea class="form-control form-control-sm" rows="1" placeholder="Reply..."></textarea>
                            <button class="btn btn-primary btn-sm" type="submit">Reply</button>
                        </div>
                    </form>
                </div>
            </div>`;
        });
        commentsList.innerHTML = html;
    }

    // Add new comment
    addCommentForm.addEventListener('submit', function (e) {
        e.preventDefault();
        const content = newCommentContent.value.trim();
        if (!content) return;
        axios.post('/ajax_add_comment/', { post_id: postId, content: content }, { headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrftoken } })
            .then(() => { fetchComments(); newCommentContent.value = ''; })
            .catch((err) => { console.error('Failed to add comment:', err); alert('Failed to add comment.'); });
    });

    // Delegate reply, delete events
    commentsList.addEventListener('click', function (e) {
        // Show reply form
        if (e.target.classList.contains('reply-btn')) {
            const card = e.target.closest('.comment-bubble');
            const form = card.querySelector('.reply-form');
            form.classList.toggle('d-none');
        }
        // Delete comment
        if (e.target.classList.contains('delete-comment-btn')) {
            if (confirm('Delete this comment?')) {
                axios.post('/delete_comment/', { id: e.target.dataset.id }, { headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrftoken } })
                    .then(() => fetchComments())
                    .catch((err) => { console.error('Failed to delete comment:', err); alert('Failed to delete comment.'); });
            }
        }
        // Delete reply
        if (e.target.classList.contains('delete-reply-btn')) {
            if (confirm('Delete this reply?')) {
                axios.post('/delete_reply/', { id: e.target.dataset.id }, { headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrftoken } })
                    .then(() => fetchComments())
                    .catch((err) => { console.error('Failed to delete reply:', err); alert('Failed to delete reply.'); });
            }
        }
    });

    // Delegate reply form submit
    commentsList.addEventListener('submit', function (e) {
        if (e.target.classList.contains('reply-form')) {
            e.preventDefault();
            const content = e.target.querySelector('textarea').value.trim();
            const parentId = e.target.getAttribute('data-id');
            console.log('DEBUG: Reply submit', { content, parentId });
            if (!content || !parentId) return;
            axios.post('/ajax_add_reply/', { post_id: postId, parent_id: parentId, content: content }, { headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrftoken } })
                .then(() => fetchComments())
                .catch((err) => { console.error('Failed to add reply:', err); alert('Failed to add reply.'); });
        }
    });

    // Utility: escape HTML
    function escapeHtml(text) {
        return text.replace(/[&<>"]/g, function (c) {
            return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
        });
    }
});

// CSRF helper
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
const csrftoken = getCookie('csrftoken'); 