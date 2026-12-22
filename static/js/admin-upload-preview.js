/*
 * admin-upload-preview.js
 * Automatically shows a preview of selected images in Django admin before uploading.
 */
document.addEventListener("DOMContentLoaded", function () {
    document.body.addEventListener("change", function (e) {
        // Only trigger for file inputs
        if (e.target.type === 'file') {
            const input = e.target;
            
            // Ensure a file was selected
            if (input.files && input.files[0]) {
                const file = input.files[0];
                
                // Only process images
                if (!file.type.startsWith('image/')) {
                    return;
                }

                const reader = new FileReader();

                reader.onload = function (e) {
                    const previewUrl = e.target.result;
                    
                    // Strategy 1: Standard definition (non-inline)
                    // Input name="image" -> Preview row class .field-image_preview
                    const nameParts = input.name.split('-');
                    const fieldName = nameParts[nameParts.length - 1]; // Handles 'image' or 'prefix-0-image'
                    
                    // Attempt to find specific preview field based on naming convention
                    // We assume preview field is named "{fieldname}_preview"
                    const previewClass = "field-" + fieldName + "_preview";
                    
                    // Case A: Inline Row (Tabular) - look in same table row
                    const inlineRow = input.closest('tr');
                    if (inlineRow) {
                        const previewCell = inlineRow.querySelector('.' + previewClass);
                        if (previewCell) {
                            updatePreviewContainer(previewCell, previewUrl, true);
                            return;
                        }
                    }
                    
                    // Case B: Standard Form Row - look in entire form
                    const form = input.closest('form');
                    if (form) {
                        const previewRow = form.querySelector('.form-row.' + previewClass);
                        if (previewRow) {
                            // In standard view, content is usually inside .readonly
                            const textContainer = previewRow.querySelector('.readonly') || previewRow;
                            updatePreviewContainer(textContainer, previewUrl, false);
                            return;
                        }
                    }
                    
                    // Case C: Fallback - if specific preview field not found, 
                    // maybe try to append to the file input wrapper itself? 
                    // (User didn't strictly ask for this but it's good UX if configured preview is missing)
                };

                reader.readAsDataURL(file);
            }
        }
    });

    function updatePreviewContainer(container, src, isInline) {
        // check if image container already exists
        let imgContainer = container.querySelector('.field-image-preview');
        
        if (!imgContainer) {
            // It doesn't exist (likely empty readonly field showing "-")
            // Clear current text (like "-") and add our structure
            
            const styles = isInline 
                ? 'max-height: 100px; max-width: 150px;' 
                : 'max-height: 300px;';
                
            const html = `
                <div class="field-image-preview" style="margin-top: 10px;">
                    <img src="${src}" style="${styles} border: 2px solid #28a745; border-radius: 8px;">
                </div>
            `;
            container.innerHTML = html;
        } else {
            // Update existing image
            const img = imgContainer.querySelector('img');
            img.src = src;
            img.style.display = 'block';
            img.style.border = '2px solid #28a745'; // Green border to indicate "New Selection"
        }
    }
});
