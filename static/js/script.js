let predictionChart = null;
let featuresChart = null;

document.getElementById('predictionForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const submitBtn = document.getElementById('submitBtn');
    const resultDiv = document.getElementById('result');
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';

    const formData = {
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
            body: JSON.stringify(formData)
        });

        const result = await response.json();

        if (response.ok) {
            resultDiv.classList.remove('hidden');
            resultDiv.classList.add('animate__animated', 'animate__fadeIn');
            
            document.getElementById('threatLevel').textContent = result.threat_level;
            document.getElementById('confidence').textContent = result.confidence;
            
            const badge = document.getElementById('statusBadge');
            badge.textContent = result.threat_level;
            
            let color = '#22c55e'; 
            if (result.threat_level === 'High') color = '#ef4444';
            else if (result.threat_level === 'Medium') color = '#f59e0b';
            
            document.getElementById('threatLevel').style.color = color;
            badge.style.backgroundColor = color;
            badge.style.color = 'white';

            updateCharts(result.probabilities, formData);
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

function updateCharts(probabilities, formData) {
    // 1. Threat Probability Chart (Doughnut)
    const ctxProb = document.getElementById('predictionChart').getContext('2d');
    if (predictionChart) predictionChart.destroy();
    predictionChart = new Chart(ctxProb, {
        type: 'doughnut',
        data: {
            labels: Object.keys(probabilities),
            datasets: [{
                data: Object.values(probabilities).map(p => p * 100),
                backgroundColor: ['#ef4444', '#22c55e', '#f59e0b'], // High, Low, Medium
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' },
                title: { display: true, text: 'Threat Distribution (%)' }
            },
            cutout: '60%'
        }
    });

    // 2. Feature Analysis Chart (Radar)
    const ctxFeat = document.getElementById('featuresChart').getContext('2d');
    if (featuresChart) featuresChart.destroy();
    
    // Normalize some values for visualization
    const normalizedData = [
        Math.min(formData.packet_size / 1500, 1) * 100,
        (formData.failed_login_attempts / 10) * 100,
        Math.min(formData.data_transfer_rate_kbps / 5000, 1) * 100,
        formData.malware_signature_detected * 100,
        formData.unusual_traffic * 100
    ];

    featuresChart = new Chart(ctxFeat, {
        type: 'radar',
        data: {
            labels: ['Packet Size', 'Failed Logins', 'Transfer Rate', 'Malware', 'Unusual Traffic'],
            datasets: [{
                label: 'Normalized Input Values',
                data: normalizedData,
                backgroundColor: 'rgba(37, 99, 235, 0.2)',
                borderColor: '#2563eb',
                pointBackgroundColor: '#2563eb',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { display: false }
                }
            },
            plugins: {
                title: { display: true, text: 'Network Feature Analysis' }
            }
        }
    });
}
