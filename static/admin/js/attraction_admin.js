// Attraction Admin Enhancements
document.addEventListener('DOMContentLoaded', function() {
    // Auto-generate slug from name
    const nameInput = document.querySelector('#id_name');
    const slugInput = document.querySelector('#id_slug');
    
    if (nameInput && slugInput && !slugInput.value) {
        nameInput.addEventListener('input', function() {
            slugInput.value = slugify(this.value);
        });
    }
    
    // Preview hero image
    const heroImageInput = document.querySelector('#id_hero_image');
    const previewContainer = document.createElement('div');
    previewContainer.className = 'hero-preview';
    
    if (heroImageInput) {
        heroImageInput.parentElement.appendChild(previewContainer);
        
        heroImageInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    previewContainer.innerHTML = `
                        <img src="${e.target.result}" 
                             style="max-width: 300px; max-height: 200px; 
                                    border-radius: 8px; margin-top: 8px;" />
                    `;
                };
                reader.readAsDataURL(file);
            }
        });
    }
});

// Slug generation helper
function slugify(text) {
    return text
        .toLowerCase()
        .replace(/[^\w ]+/g, '')
        .replace(/ +/g, '-');
}