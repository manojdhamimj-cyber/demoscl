document.addEventListener("DOMContentLoaded", function () {
    // Create Lightbox Elements
    const lightbox = document.createElement("div");
    lightbox.id = "admin-image-lightbox";
    
    // Lightbox HTML matches the admin theme style
    lightbox.innerHTML = `
        <div class="lightbox-overlay"></div>
        <div class="lightbox-container">
            <span class="lightbox-close">&times;</span>
            <img class="lightbox-image" src="" alt="Preview">
        </div>
    `;
    
    document.body.appendChild(lightbox);
    
    // HTML Element References
    const lightboxImg = lightbox.querySelector(".lightbox-image");
    const closeBtn = lightbox.querySelector(".lightbox-close");
    const overlay = lightbox.querySelector(".lightbox-overlay");
    
    // Function to open lightbox
    function openLightbox(src) {
        lightboxImg.src = src;
        lightbox.classList.add("active");
        document.body.style.overflow = "hidden"; // Prevent scrolling
    }
    
    // Function to close lightbox
    function closeLightbox() {
        lightbox.classList.remove("active");
        document.body.style.overflow = ""; // Restore scrolling
        setTimeout(() => {
            lightboxImg.src = "";
        }, 300);
    }
    
    // Attach click events to all preview images
    // We use event delegation since some images might be added dynamically (inlines)
    document.body.addEventListener("click", function(e) {
        // Check if clicked element is an image inside a preview container
        if (e.target.tagName === "IMG" && e.target.closest(".field-image-preview")) {
            e.preventDefault();
            e.stopPropagation();
            openLightbox(e.target.src);
        }
        
        // Also check for the small previews in list view
        if (e.target.tagName === "IMG" && e.target.closest("td.field-image_preview_small")) {
            e.preventDefault();
            e.stopPropagation();
            openLightbox(e.target.src);
        }
    });
    
    // Close events
    closeBtn.addEventListener("click", closeLightbox);
    overlay.addEventListener("click", closeLightbox);
    
    // Close on ESC key
    document.addEventListener("keydown", function(e) {
        if (e.key === "Escape" && lightbox.classList.contains("active")) {
            closeLightbox();
        }
    });
});
