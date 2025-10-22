// DYNAMIC COMMENT SECTION JS
// Assumes axios is loaded

document.addEventListener('DOMContentLoaded', function () {
    const postId = window.location.pathname.split('/').filter(Boolean).pop(); // assumes /blogdetails/<id>/
    const commentsSection = document.getElementById('comments-section');
    const addCommentForm = document.getElementById('add-comment-form');
    const newCommentContent = document.getElementById('new-comment-content');

    // Fetch and render all comments
    function fetchComments() {
        axios.get(`/get_comments/?post_id=${postId}`)
            .then(res => renderComments(res.data))
            .catch(() => { commentsSection.innerHTML = '<div class="text-danger">Failed to load comments.</div>'; });
    }

    // Render comments and replies
    function renderComments(data) {
        let html = '';
        data.comments.forEach(comment => {
            html += `<div class="card mb-2"><div class="card-body p-2">
                <div class="d-flex justify-content-between align-items-center">
                    <b>${escapeHtml(comment.user)}</b>
                    <span class="text-muted small">${comment.date}</span>
                </div>
                <div>${escapeHtml(comment.content)}</div>
                <div class="d-flex gap-2 mt-1">
                    <button class="btn btn-link btn-sm text-primary reply-btn" data-id="${comment.id}">Reply</button>
                    ${comment.can_delete ? `<button class="btn btn-link btn-sm text-danger delete-comment-btn" data-id="${comment.id}">Delete</button>` : ''}
                </div>
                <div class="replies ms-4 mt-2">`;
            comment.replies.forEach(reply => {
                html += `<div class="card mb-1"><div class="card-body p-2">
                    <div class="d-flex justify-content-between align-items-center">
                        <b>${escapeHtml(reply.user)}</b>
                        <span class="text-muted small">${reply.date}</span>
                    </div>
                    <div>${escapeHtml(reply.content)}</div>
                    <div class="d-flex gap-2 mt-1">
                        ${reply.can_delete ? `<button class="btn btn-link btn-sm text-danger delete-reply-btn" data-id="${reply.id}">Delete</button>` : ''}
                    </div>
                </div></div>`;
            });
            html += `</div>
                <form class="reply-form mt-2 d-none" data-id="${comment.id}">
                    <div class="input-group">
                        <textarea class="form-control form-control-sm" rows="1" placeholder="Reply..."></textarea>
                        <button class="btn btn-primary btn-sm" type="submit">Reply</button>
                    </div>
                </form>
            </div></div>`;
        });
        commentsSection.innerHTML = html;
    }

    // Add new comment
    addCommentForm.addEventListener('submit', function (e) {
        e.preventDefault();
        const content = newCommentContent.value.trim();
        if (!content) return;
        axios.post('/ajax_add_comment/', { post_id: postId, content: content })
            .then(() => { fetchComments(); newCommentContent.value = ''; })
            .catch(() => alert('Failed to add comment.'));
    });

    // Delegate reply, delete events
    commentsSection.addEventListener('click', function (e) {
        // Show reply form
        if (e.target.classList.contains('reply-btn')) {
            const card = e.target.closest('.card-body');
            const form = card.querySelector('.reply-form');
            form.classList.toggle('d-none');
        }
        // Delete comment
        if (e.target.classList.contains('delete-comment-btn')) {
            if (confirm('Delete this comment?')) {
                axios.post('/delete_comment/', { id: e.target.dataset.id })
                    .then(() => fetchComments())
                    .catch(() => alert('Failed to delete comment.'));
            }
        }
        // Delete reply
        if (e.target.classList.contains('delete-reply-btn')) {
            if (confirm('Delete this reply?')) {
                axios.post('/delete_reply/', { id: e.target.dataset.id })
                    .then(() => fetchComments())
                    .catch(() => alert('Failed to delete reply.'));
            }
        }
    });

    // Delegate reply form submit
    commentsSection.addEventListener('submit', function (e) {
        if (e.target.classList.contains('reply-form')) {
            e.preventDefault();
            const content = e.target.querySelector('textarea').value.trim();
            if (!content) return;
            const parentId = e.target.dataset.id;
            axios.post('/ajax_add_reply/', { post_id: postId, parent_id: parentId, content: content })
                .then(() => fetchComments())
                .catch(() => alert('Failed to add reply.'));
        }
    });

    // Utility: escape HTML
    function escapeHtml(text) {
        return text.replace(/[&<>"]/g, function (c) {
            return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
        });
    }

    fetchComments();
}); 