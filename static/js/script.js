let predictionChart = null;

document.getElementById('predictionForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const submitBtn = document.getElementById('submitBtn');
    const resultDiv = document.getElementById('result');
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';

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
            resultDiv.classList.remove('hidden');
            resultDiv.classList.add('animate__animated', 'animate__fadeInRight');
            
            document.getElementById('threatLevel').textContent = result.threat_level;
            document.getElementById('confidence').textContent = result.confidence;
            
            const badge = document.getElementById('statusBadge');
            badge.textContent = result.threat_level;
            
            // Color coding
            const highlight = document.getElementById('threatLevel');
            let color = '#22c55e'; // Low
            let bg = 'rgba(34, 197, 94, 0.1)';
            if (result.threat_level === 'High') {
                color = '#ef4444';
                bg = 'rgba(239, 68, 68, 0.1)';
            } else if (result.threat_level === 'Medium') {
                color = '#f59e0b';
                bg = 'rgba(245, 158, 11, 0.1)';
            }
            highlight.style.color = color;
            badge.style.backgroundColor = color;
            badge.style.color = 'white';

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
        submitBtn.innerHTML = '<i class="fas fa-search"></i> Start Analysis';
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
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: labels.map(label => {
                    if (label === 'High') return '#ef4444';
                    if (label === 'Medium') return '#f59e0b';
                    return '#22c55e';
                }),
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20,
                        font: { size: 12, family: "'Inter', sans-serif" }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return ` ${context.label}: ${context.raw.toFixed(1)}%`;
                        }
                    }
                }
            },
            cutout: '70%'
        }
    });
}
