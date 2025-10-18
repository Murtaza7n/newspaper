document.addEventListener('DOMContentLoaded', function() {
    // Function to format file size
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // Function to compress image
    function compressImage(file, targetKB = 500, quality = 0.8) {
        return new Promise((resolve) => {
            const canvas = document.createElement('canvas');
            const ctx = canvas.getContext('2d');
            const img = new Image();
            
            img.onload = function() {
                // Calculate new dimensions
                let { width, height } = img;
                const maxDimension = 1200; // Max width or height
                
                if (width > maxDimension || height > maxDimension) {
                    if (width > height) {
                        height = (height * maxDimension) / width;
                        width = maxDimension;
                    } else {
                        width = (width * maxDimension) / height;
                        height = maxDimension;
                    }
                }
                
                canvas.width = width;
                canvas.height = height;
                
                // Draw and compress
                ctx.drawImage(img, 0, 0, width, height);
                
                // Try different quality levels to get under target size
                let currentQuality = quality;
                const tryCompress = () => {
                    canvas.toBlob((blob) => {
                        const sizeKB = blob.size / 1024;
                        
                        if (sizeKB <= targetKB || currentQuality <= 0.1) {
                            resolve(blob);
                        } else {
                            currentQuality -= 0.1;
                            tryCompress();
                        }
                    }, 'image/jpeg', currentQuality);
                };
                
                tryCompress();
            };
            
            img.src = URL.createObjectURL(file);
        });
    }

    // Function to update file info display
    async function updateFileInfo(fileInput, sizeCell, statusCell) {
        if (fileInput.files && fileInput.files.length > 0) {
            const file = fileInput.files[0];
            const originalSizeKB = file.size / 1024;
            
            // Show initial status
            if (sizeCell) {
                sizeCell.innerHTML = `Original: ${originalSizeKB.toFixed(1)} KB`;
                sizeCell.style.color = '#ffc107';
            }
            if (statusCell) {
                statusCell.innerHTML = '🔄 Compressing...';
                statusCell.style.color = '#ffc107';
            }
            
            // If it's an image and over 500KB, compress it
            if (file.type.startsWith('image/') && originalSizeKB > 500) {
                try {
                    const compressedBlob = await compressImage(file);
                    const compressedSizeKB = compressedBlob.size / 1024;
                    
                    // Create a new file from the compressed blob
                    const compressedFile = new File([compressedBlob], file.name.replace(/\.[^/.]+$/, '.jpg'), {
                        type: 'image/jpeg',
                        lastModified: Date.now()
                    });
                    
                    // Replace the original file in the input
                    const dataTransfer = new DataTransfer();
                    dataTransfer.items.add(compressedFile);
                    fileInput.files = dataTransfer.files;
                    
                    // Update display with compressed info
                    if (sizeCell) {
                        sizeCell.innerHTML = `${compressedSizeKB.toFixed(1)} KB ✅`;
                        sizeCell.style.color = '#28a745';
                    }
                    if (statusCell) {
                        statusCell.innerHTML = '✅ Compressed successfully';
                        statusCell.style.color = '#28a745';
                    }
                } catch (error) {
                    console.error('Compression failed:', error);
                    if (sizeCell) {
                        sizeCell.innerHTML = `${originalSizeKB.toFixed(1)} KB ❌`;
                        sizeCell.style.color = '#dc3545';
                    }
                    if (statusCell) {
                        statusCell.innerHTML = '❌ Compression failed';
                        statusCell.style.color = '#dc3545';
                    }
                }
            } else {
                // File is already small enough or not an image
                if (sizeCell) {
                    sizeCell.innerHTML = `${originalSizeKB.toFixed(1)} KB ✅`;
                    sizeCell.style.color = '#28a745';
                }
                if (statusCell) {
                    if (file.type.startsWith('image/')) {
                        statusCell.innerHTML = '✅ Already under 500KB';
                    } else {
                        statusCell.innerHTML = '✅ PDF file';
                    }
                    statusCell.style.color = '#28a745';
                }
            }
        } else {
            // Reset to default state
            if (sizeCell) {
                sizeCell.innerHTML = 'No file uploaded';
                sizeCell.style.color = '#666';
            }
            if (statusCell) {
                statusCell.innerHTML = 'Will compress on save';
                statusCell.style.color = '#666';
            }
        }
    }

    // Function to compress individual file immediately
    async function compressIndividualFile(fileInput, sizeCell, statusCell) {
        if (!fileInput.files || fileInput.files.length === 0) return;
        
        const file = fileInput.files[0];
        const originalSizeKB = file.size / 1024;
        
        // Show initial status
        if (sizeCell) {
            sizeCell.innerHTML = `Original: ${originalSizeKB.toFixed(1)} KB`;
            sizeCell.style.color = '#ffc107';
        }
        if (statusCell) {
            statusCell.innerHTML = '🔄 Compressing...';
            statusCell.style.color = '#ffc107';
        }
        
        // If it's an image and over 500KB, compress it immediately
        if (file.type.startsWith('image/') && originalSizeKB > 500) {
            try {
                const compressedBlob = await compressImage(file);
                const compressedSizeKB = compressedBlob.size / 1024;
                
                // Create a new file from the compressed blob
                const compressedFile = new File([compressedBlob], file.name.replace(/\.[^/.]+$/, '.jpg'), {
                    type: 'image/jpeg',
                    lastModified: Date.now()
                });
                
                // Replace the original file in the input immediately
                const dataTransfer = new DataTransfer();
                dataTransfer.items.add(compressedFile);
                fileInput.files = dataTransfer.files;
                
                // Update display with compressed info
                if (sizeCell) {
                    sizeCell.innerHTML = `${compressedSizeKB.toFixed(1)} KB ✅`;
                    sizeCell.style.color = '#28a745';
                }
                if (statusCell) {
                    statusCell.innerHTML = '✅ Compressed successfully';
                    statusCell.style.color = '#28a745';
                }
            } catch (error) {
                console.error('Compression failed:', error);
                if (sizeCell) {
                    sizeCell.innerHTML = `${originalSizeKB.toFixed(1)} KB ❌`;
                    sizeCell.style.color = '#dc3545';
                }
                if (statusCell) {
                    statusCell.innerHTML = '❌ Compression failed';
                    statusCell.style.color = '#dc3545';
                }
            }
        } else {
            // File is already small enough or not an image
            if (sizeCell) {
                sizeCell.innerHTML = `${originalSizeKB.toFixed(1)} KB ✅`;
                sizeCell.style.color = '#28a745';
            }
            if (statusCell) {
                if (file.type.startsWith('image/')) {
                    statusCell.innerHTML = '✅ Already under 500KB';
                } else {
                    statusCell.innerHTML = '✅ PDF file';
                }
                statusCell.style.color = '#28a745';
            }
        }
    }

    // Monitor for dynamically added inline forms
    const observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
            if (mutation.type === 'childList') {
                // Check for new file inputs
                mutation.addedNodes.forEach(function(node) {
                    if (node.nodeType === 1) { // Element node
                        const fileInputs = node.querySelectorAll ? node.querySelectorAll('input[type="file"]') : [];
                        fileInputs.forEach(setupFileInput);
                        
                        // Also check if the node itself is a file input
                        if (node.tagName === 'INPUT' && node.type === 'file') {
                            setupFileInput(node);
                        }
                    }
                });
            }
        });
    });

    // Start observing
    observer.observe(document.body, {
        childList: true,
        subtree: true
    });

    // Setup function for individual file inputs
    function setupFileInput(fileInput) {
        if (fileInput.dataset.setupComplete) return;
        fileInput.dataset.setupComplete = 'true';
        
        // Find the corresponding cells in the same row
        const row = fileInput.closest('tr');
        if (!row) return;
        
        const cells = row.querySelectorAll('td');
        let sizeCell = null;
        let statusCell = null;
        
        // Find the cells that contain our custom fields
        cells.forEach(cell => {
            if (cell.textContent.includes('No file uploaded') || cell.textContent.includes('Will compress on save')) {
                if (!sizeCell) {
                    sizeCell = cell;
                } else if (!statusCell) {
                    statusCell = cell;
                }
            }
        });
        
        // Add event listener for individual file compression
        fileInput.addEventListener('change', function() {
            if (this.files && this.files.length > 0) {
                compressIndividualFile(this, sizeCell, statusCell);
            } else {
                // Reset display when no file selected
                if (sizeCell) {
                    sizeCell.innerHTML = 'No file uploaded';
                    sizeCell.style.color = '#666';
                }
                if (statusCell) {
                    statusCell.innerHTML = 'Will compress on save';
                    statusCell.style.color = '#666';
                }
            }
        });
        
        // Initial update
        updateFileInfo(fileInput, sizeCell, statusCell);
    }

    // Setup existing file inputs
    document.querySelectorAll('input[type="file"]').forEach(setupFileInput);

    // Also setup when inline forms are added
    if (window.django && window.django.jQuery) {
        window.django.jQuery(document).on('formset:added', function(event, $row, formsetName) {
            setTimeout(function() {
                $row.find('input[type="file"]').each(function() {
                    setupFileInput(this);
                });
            }, 100);
        });
    }
});
