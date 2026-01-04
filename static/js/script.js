let predictionChart = null;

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
            let color = '#27ae60'; // Low
            if (result.threat_level === 'High') {
                color = '#e74c3c';
            } else if (result.threat_level === 'Medium') {
                color = '#f39c12';
            }
            highlight.style.color = color;

            // Update Graph
            updateChart(result.probabilities);
            
            // Scroll to result
            resultDiv.scrollIntoView({ behavior: 'smooth' });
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

function updateChart(probabilities) {
    const ctx = document.getElementById('predictionChart').getContext('2d');
    const labels = Object.keys(probabilities);
    const data = Object.values(probabilities).map(p => p * 100);

    if (predictionChart) {
        predictionChart.destroy();
    }

    predictionChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Confidence (%)',
                data: data,
                backgroundColor: labels.map(label => {
                    if (label === 'High') return 'rgba(231, 76, 60, 0.7)';
                    if (label === 'Medium') return 'rgba(243, 156, 18, 0.7)';
                    return 'rgba(46, 204, 113, 0.7)';
                }),
                borderColor: labels.map(label => {
                    if (label === 'High') return 'rgba(231, 76, 60, 1)';
                    if (label === 'Medium') return 'rgba(243, 156, 18, 1)';
                    return 'rgba(46, 204, 113, 1)';
                }),
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}
