document.addEventListener('DOMContentLoaded', function () {
    // Initialize buttons once the DOM is fully loaded
    setupLikeButtons();
    setupEditButtons();
});

function toggleLike(postId) {
    // Send a POST request to toggle the like status of the post
    fetch(`/like/${postId}`, {
        method: 'POST',
    })
    .then(response => response.json())
    .then(result => {
        if (result.liked !== undefined && result.likes_count !== undefined) {
            // Update the displayed like count
            document.querySelector(`#like-count-${postId}`).textContent = result.likes_count;

            // Change the heart icon style based on the like status
            const heartIcon = document.querySelector(`#like-btn-${postId} .heart-icon`);
            heartIcon.classList.toggle('liked', result.liked);
            heartIcon.classList.toggle('far', !result.liked);
            heartIcon.classList.toggle('fas', result.liked);
        } else {
            console.error("Error toggling like:", result.error);
        }
    })
    .catch(error => console.error("Fetch error:", error)); // Network error handling
}

// Setup like buttons for each post
function setupLikeButtons() {
    document.querySelectorAll('.like-btn').forEach(button => {
        button.onclick = event => {
            event.preventDefault();
            const postId = button.dataset.postId; // Get the post ID from button data
            toggleLike(postId);
        };
    });
}

// Setup edit buttons for each post
function setupEditButtons() {
    document.querySelectorAll('.edit-btn').forEach(button => {
        button.onclick = event => {
            event.preventDefault();
            const postId = button.dataset.postId; // Get the post ID from button data
            enterEditMode(postId);
        };
    });
}

// Enter edit mode for a post
function enterEditMode(postId) {
    const postContentElement = document.getElementById(`post-content-${postId}`);
    const originalContent = postContentElement.textContent;

    // Replace the post content with a textarea for editing
    const textarea = document.createElement('textarea');
    textarea.className = 'edit-textarea';
    textarea.value = originalContent;
    postContentElement.replaceWith(textarea);

    // Create Save and Cancel buttons
    const saveButton = document.createElement('button');
    saveButton.textContent = 'Save';
    saveButton.className = 'btn btn-primary mt-2';
    saveButton.onclick = () => savePost(postId, textarea.value);

    const cancelButton = document.createElement('button');
    cancelButton.textContent = 'Cancel';
    cancelButton.className = 'btn btn-secondary mt-2 ml-2';
    cancelButton.onclick = () => exitEditMode(postId, originalContent);

    // Add Save and Cancel buttons to the post div
    const buttonContainer = document.createElement('div');
    buttonContainer.className = 'edit-buttons';
    buttonContainer.appendChild(saveButton);
    buttonContainer.appendChild(cancelButton);

    const postDiv = document.getElementById(`post-${postId}`);
    postDiv.appendChild(buttonContainer);
}

// Save the edited post content
function savePost(postId, newContent) {
    fetch(`/edit_post/${postId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: newContent })
    })
    .then(response => response.json())
    .then(result => {
        if (result.success) {
            // Update the post content after successful save
            const postContentElement = document.createElement('p');
            postContentElement.className = 'post-content';
            postContentElement.id = `post-content-${postId}`;
            postContentElement.textContent = newContent;

            // Replace the textarea with the updated post content
            const textarea = document.querySelector(`#post-${postId} .edit-textarea`);
            textarea.replaceWith(postContentElement);

            // Remove Save and Cancel buttons after saving
            const buttonContainer = document.querySelector(`#post-${postId} .edit-buttons`);
            buttonContainer.remove();
        } else {
            console.error("Error updating post:", result.error);
        }
    })
    .catch(error => console.error("Fetch error:", error)); // Network error handling
}

// Exit edit mode without saving changes
function exitEditMode(postId, originalContent) {
    // Restore the original post content
    const textarea = document.querySelector(`#post-${postId} .edit-textarea`);
    const postContentElement = document.createElement('p');
    postContentElement.className = 'post-content';
    postContentElement.id = `post-content-${postId}`;
    postContentElement.textContent = originalContent;
    textarea.replaceWith(postContentElement);

    // Remove Save and Cancel buttons after exiting edit mode
    const buttonContainer = document.querySelector(`#post-${postId} .edit-buttons`);
    buttonContainer.remove();
}
