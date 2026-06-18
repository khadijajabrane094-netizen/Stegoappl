// script.js - نسخة جديدة ومبسطة

document.addEventListener("DOMContentLoaded", function() {
    // البحث عن الزر
    var button = document.getElementById('btn-interactif');
    
    if (button) {
        // عند الضغط على الزر
        button.addEventListener('click', function(event) {
            // تغيير النص
            this.innerHTML = '⚡ Protocol Initialisé !';
            this.style.background = 'linear-gradient(135deg, #00f2fe, #a855f7)';
            this.style.transform = 'scale(0.95)';
            
            // بعد ثانيتين يرجع للطبيعي
            setTimeout(function() {
                button.innerHTML = '🔒 Initialiser le Protocol';
                button.style.background = 'linear-gradient(135deg, #1DB954, #1ed760)';
                button.style.transform = 'scale(1)';
            }, 2000);
        });
    }
});