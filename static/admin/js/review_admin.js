// Review Admin Enhancements
document.addEventListener('DOMContentLoaded', function() {
    // Bulk moderation actions
    const actionSelect = document.querySelector('[name="action"]');
    const submitButton = document.querySelector('[name="index"]');
    
    if (actionSelect && submitButton) {
        submitButton.addEventListener('click', function(e) {
            const action = actionSelect.value;
            if (['approve_reviews', 'reject_reviews', 'mark_as_spam'].includes(action)) {
                const confirmed = confirm(
                    `Are you sure you want to ${action.replace('_', ' ')} the selected reviews?`
                );
                if (!confirmed) {
                    e.preventDefault();
                }
            }
        });
    }
    
    // Rating filter visualization
    const ratingFilters = document.querySelectorAll('.rating-filter');
    ratingFilters.forEach(function(filter) {
        filter.addEventListener('click', function() {
            ratingFilters.forEach(f => f.classList.remove('active'));
            this.classList.add('active');
        });
    });
});