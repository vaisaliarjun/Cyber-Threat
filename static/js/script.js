document.getElementById('predictionForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const submitBtn = document.getElementById('submitBtn');
    const resultDiv = document.getElementById('result');
    submitBtn.disabled = true;
    submitBtn.textContent = 'Analyzing...';

    const data = {
        packet_size: document.getElementById('packet_size').value,
        protocol: document.getElementById('protocol').value,
        source_port: document.getElementById('source_port').value,
        destination_port: document.getElementById('destination_port').value,
        failed_login_attempts: document.getElementById('failed_login_attempts').value,
        data_transfer_rate_kbps: document.getElementById('data_transfer_rate_kbps').value,
        malware_signature_detected: document.getElementById('malware_signature_detected').value,
        unusual_traffic: document.getElementById('unusual_traffic').value
    };

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            document.getElementById('threatLevel').textContent = result.threat_level;
            document.getElementById('confidence').textContent = result.confidence;
            resultDiv.classList.remove('hidden');
            
            // Color coding based on threat level
            const highlight = document.querySelector('.highlight');
            if (result.threat_level === 'High') {
                highlight.style.color = '#e74c3c';
            } else if (result.threat_level === 'Medium') {
                highlight.style.color = '#f39c12';
            } else {
                highlight.style.color = '#27ae60';
            }
        } else {
            alert('Error: ' + result.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred during detection.');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Detect Threat';
    }
});
