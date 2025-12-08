// Make citations clickable and scroll to references
(function() {
    'use strict';
    
    function makeCitationsClickable() {
        const citations = document.querySelectorAll('.citation[data-cites]');
        
        citations.forEach(citation => {
            const citeIds = citation.getAttribute('data-cites');
            if (!citeIds) return;
            
            // Split by space to handle multiple citations
            const citeIdArray = citeIds.trim().split(/\s+/);
            
            // If multiple citations, make each part clickable
            if (citeIdArray.length > 1) {
                const originalText = citation.textContent;
                citation.innerHTML = '';
                citation.style.display = 'inline';
                
                // Split the text by semicolons to match individual citations
                const textParts = originalText.split(';').map(part => part.trim());
                
                textParts.forEach((textPart, index) => {
                    const span = document.createElement('span');
                    span.textContent = textPart;
                    span.className = 'citation-part';
                    
                    const citeId = citeIdArray[index] || citeIdArray[0];
                    
                    span.addEventListener('click', function(e) {
                        e.preventDefault();
                        e.stopPropagation();
                        
                        let targetElement = document.getElementById('ref-' + citeId);
                        if (!targetElement) {
                            targetElement = document.getElementById(citeId);
                        }
                        
                        if (targetElement) {
                            window.location.hash = targetElement.id;
                            targetElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
                        }
                    });
                    
                    citation.appendChild(span);
                    
                    // Add semicolon separator except for last item
                    if (index < textParts.length - 1) {
                        const sep = document.createElement('span');
                        sep.className = 'citation-separator';
                        sep.textContent = ';';
                        citation.appendChild(sep);
                        citation.appendChild(document.createTextNode(' '));
                    }
                });
            } else {
                // Single citation - existing behavior
                const citeId = citeIdArray[0];
                citation.style.cursor = 'pointer';
                
                citation.addEventListener('click', function(e) {
                    e.preventDefault();
                    
                    let targetElement = document.getElementById('ref-' + citeId);
                    if (!targetElement) {
                        targetElement = document.getElementById(citeId);
                    }
                    
                    if (targetElement) {
                        window.location.hash = targetElement.id;
                        targetElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    }
                });
            }
        });
        
        console.log('Made ' + citations.length + ' citations clickable');
    }
    
    // Run on DOM load
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', makeCitationsClickable);
    } else {
        makeCitationsClickable();
    }
})();
