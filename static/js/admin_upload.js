document.addEventListener('DOMContentLoaded', function () {

    // Config
    const MAX_SIZE_MB = 2;
    const MAX_SIZE_BYTES = MAX_SIZE_MB * 1024 * 1024;

    function initFileUploads() {
        const fileInputs = document.querySelectorAll('input[type="file"]');

        fileInputs.forEach(input => {
            if (input.dataset.uploadInitialized) return;
            input.dataset.uploadInitialized = 'true';

            // Create wrapper if not exists
            const wrapper = document.createElement('div');
            wrapper.className = 'admin-upload-wrapper';
            input.parentNode.insertBefore(wrapper, input);
            wrapper.appendChild(input);

            // Create Info Box (Hidden initially)
            const infoBox = document.createElement('div');
            infoBox.className = 'admin-upload-info';
            infoBox.innerHTML = `
                <div class="upload-preview-container">
                    <img src="" alt="Preview" class="upload-preview-img hidden">
                    <div class="upload-placeholder-icon">
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="#3b82f6" class="w-12 h-12">
                          <path stroke-linecap="round" stroke-linejoin="round" d="M12 16.5V9.75m0 0l3 3m-3-3l-3 3M6.75 19.5a4.5 4.5 0 01-1.41-8.775 5.25 5.25 0 0110.233-2.33 3 3 0 013.758 3.848A3.752 3.752 0 0118 19.5H6.75z" />
                        </svg>
                        <p class="upload-helper-text">Click or Drag to Upload Image</p>
                        <p class="upload-limits">Max Size: ${MAX_SIZE_MB}MB | Formats: JPG, PNG, WEBP</p>
                    </div>
                </div>
                <div class="upload-file-details hidden">
                    <span class="file-name"></span>
                    <span class="file-meta"></span>
                </div>
            `;
            wrapper.appendChild(infoBox);

            // Handle File Selection
            input.addEventListener('change', function (e) {
                const file = e.target.files[0];
                const previewImg = infoBox.querySelector('.upload-preview-img');
                const placeholder = infoBox.querySelector('.upload-placeholder-icon');
                const fileDetails = infoBox.querySelector('.upload-file-details');
                const fileNameSpan = infoBox.querySelector('.file-name');
                const fileMetaSpan = infoBox.querySelector('.file-meta');

                if (file) {
                    // Show Details
                    fileDetails.classList.remove('hidden');
                    fileNameSpan.textContent = file.name;

                    const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
                    fileMetaSpan.textContent = `(${sizeMB} MB, ${file.type})`;

                    // Validation Style
                    if (file.size > MAX_SIZE_BYTES) {
                        wrapper.classList.add('error');
                        fileMetaSpan.innerHTML += ` <span class="text-red-500 font-bold">⚠️ Too Large (Max ${MAX_SIZE_MB}MB)</span>`;
                    } else {
                        wrapper.classList.remove('error');
                    }

                    // Image Preview
                    if (file.type.startsWith('image/')) {
                        const reader = new FileReader();
                        reader.onload = function (e) {
                            previewImg.src = e.target.result;
                            previewImg.classList.remove('hidden');
                            placeholder.classList.add('hidden'); // Hide icon when image shows
                        }
                        reader.readAsDataURL(file);
                    } else {
                        // Not an image
                        previewImg.classList.add('hidden');
                        placeholder.classList.remove('hidden');
                    }
                } else {
                    // Reset
                    previewImg.classList.add('hidden');
                    placeholder.classList.remove('hidden');
                    fileDetails.classList.add('hidden');
                    wrapper.classList.remove('error');
                }
            });
        });
    }

    // Run on load and after standard Django admin interactions (if any HTMX/AJAX)
    initFileUploads();
});
