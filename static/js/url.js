let header = document.querySelector("header");
let main = document.querySelector("main");
main.style.paddingTop = header.offsetHeight + "px";
let link = document.querySelector(".links");
function menu() {
    link.classList.toggle("active");
}
function toggleDiv(a) {
    a = a.parentNode.parentNode.parentNode;
    replybox = a.querySelector('.comment-box');
    if (replybox.style.display === "none") {
        replybox.style.display = "block";
    } else {
        replybox.style.display = "none";
    }
}

document.addEventListener('DOMContentLoaded', function () {
    // Delete comment
    document.body.addEventListener('click', function (e) {
        if (e.target.classList.contains('delete-comment-btn')) {
            const commentId = e.target.getAttribute('data-comment-id');
            if (confirm('Delete this comment?')) {
                fetch('/delete_comment/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify({ id: commentId })
                })
                    .then(res => res.json())
                    .then(data => {
                        if (data.success) {
                            e.target.closest('.comment-bubble').parentElement.remove();
                        }
                    });
            }
        }
        // Delete reply
        if (e.target.classList.contains('delete-reply-btn')) {
            const replyId = e.target.getAttribute('data-reply-id');
            if (confirm('Delete this reply?')) {
                fetch('/delete_reply/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify({ id: replyId })
                })
                    .then(res => res.json())
                    .then(data => {
                        if (data.success) {
                            e.target.closest('.reply-bubble').parentElement.remove();
                        }
                    });
            }
        }
    });
});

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
