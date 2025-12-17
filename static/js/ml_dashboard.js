class MLDashboard {
    constructor() {
        this.trainBtn = document.getElementById('trainBtn');
        this.trainingProgress = document.getElementById('trainingProgress');
        this.progressFill = document.getElementById('progressFill');
        this.progressText = document.getElementById('progressText');
        this.trainingStatus = document.getElementById('trainingStatus');
        this.resultsPanel = document.getElementById('resultsPanel');
        this.metricsPanel = document.getElementById('metricsPanel');
        this.featurePanel = document.getElementById('featurePanel');
        
        this.init();
    }
    
    async init() {
        this.loadDatasetStats();
        this.loadExistingResults();
        
        this.trainBtn.addEventListener('click', () => this.startTraining());
    }
    
    async loadDatasetStats() {
        try {
            const response = await fetch('/api/ml/dataset-stats');
            const stats = await response.json();
            
            this.displayStats(stats);
            this.createGenreChart(stats.genre_distribution);
            this.createYearChart(stats.year_distribution);
            this.createInsights(stats);
        } catch (error) {
            console.error('Error loading dataset stats:', error);
        }
    }
    
    displayStats(stats) {
        document.getElementById('totalMovies').textContent = stats.total_movies.toLocaleString();
        document.getElementById('avgRating').textContent = stats.rating_stats.mean.toFixed(2);
        document.getElementById('totalGenres').textContent = stats.genres.length;
        document.getElementById('avgBudget').textContent = 
            '$' + (stats.budget_stats.mean / 1000000).toFixed(1) + 'M';
    }
    
    createGenreChart(genreData) {
        const sortedGenres = Object.entries(genreData).sort((a, b) => b[1] - a[1]);
        const genres = sortedGenres.map(item => item[0]);
        const counts = sortedGenres.map(item => item[1]);
        
        const data = [{
            x: genres,
            y: counts,
            type: 'bar',
            marker: {
                color: '#6366f1',
                line: { color: '#818cf8', width: 1 }
            }
        }];
        
        const layout = {
            paper_bgcolor: '#0f0f0f',
            plot_bgcolor: '#0f0f0f',
            font: { color: '#e5e5e5' },
            xaxis: { 
                gridcolor: '#252525',
                tickangle: -45
            },
            yaxis: { 
                gridcolor: '#252525',
                title: 'Number of Movies'
            },
            margin: { t: 20, b: 80 }
        };
        
        Plotly.newPlot('genreChart', data, layout, {responsive: true});
    }
    
    createYearChart(yearData) {
        const sortedYears = Object.entries(yearData).sort((a, b) => parseInt(a[0]) - parseInt(b[0]));
        const years = sortedYears.map(item => item[0]);
        const counts = sortedYears.map(item => item[1]);
        
        const data = [{
            x: years,
            y: counts,
            type: 'scatter',
            mode: 'lines+markers',
            line: {
                color: '#818cf8',
                width: 3
            },
            marker: {
                color: '#6366f1',
                size: 6
            },
            fill: 'tozeroy',
            fillcolor: 'rgba(99, 102, 241, 0.1)'
        }];
        
        const layout = {
            paper_bgcolor: '#0f0f0f',
            plot_bgcolor: '#0f0f0f',
            font: { color: '#e5e5e5' },
            xaxis: { 
                gridcolor: '#252525',
                title: 'Year'
            },
            yaxis: { 
                gridcolor: '#252525',
                title: 'Number of Movies'
            },
            margin: { t: 20 }
        };
        
        Plotly.newPlot('yearChart', data, layout, {responsive: true});
    }
    
    createInsights(stats) {
        const insights = [
            {
                icon: '🎬',
                text: `Dataset contains <strong>${stats.total_movies.toLocaleString()} movies</strong> spanning from ${stats.year_range.min} to ${stats.year_range.max}`
            },
            {
                icon: '⭐',
                text: `Average rating is <strong>${stats.rating_stats.mean.toFixed(2)}</strong> with ratings ranging from ${stats.rating_stats.min} to ${stats.rating_stats.max}`
            },
            {
                icon: '💰',
                text: `Total box office revenue: <strong>$${(stats.revenue_stats.total / 1000000000).toFixed(2)}B</strong> across all movies`
            },
            {
                icon: '📊',
                text: `Most common genre is <strong>${Object.entries(stats.genre_distribution).sort((a, b) => b[1] - a[1])[0][0]}</strong> with ${Object.entries(stats.genre_distribution).sort((a, b) => b[1] - a[1])[0][1]} movies`
            },
            {
                icon: '🎭',
                text: `Top director: <strong>${Object.keys(stats.top_directors)[0]}</strong> with ${Object.values(stats.top_directors)[0]} films`
            }
        ];
        
        const html = insights.map(insight => `
            <div class="insight-item">
                <div class="insight-icon">${insight.icon}</div>
                <div class="insight-text">${insight.text}</div>
            </div>
        `).join('');
        
        document.getElementById('insightsContent').innerHTML = html;
    }
    
    async startTraining() {
        this.trainBtn.disabled = true;
        this.trainingProgress.style.display = 'block';
        this.trainingStatus.textContent = 'Training in progress...';
        
        this.animateProgress(0, 90, 1000);
        
        try {
            const response = await fetch('/api/ml/train', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            
            const results = await response.json();
            
            this.animateProgress(90, 100, 500);
            
            setTimeout(() => {
                this.displayResults(results);
                this.trainingStatus.textContent = 'Training completed successfully!';
                this.trainBtn.disabled = false;
            }, 500);
            
        } catch (error) {
            this.trainingStatus.textContent = 'Training failed. Please try again.';
            this.trainBtn.disabled = false;
            console.error('Training error:', error);
        }
    }
    
    animateProgress(start, end, duration) {
        const startTime = Date.now();
        const animate = () => {
            const elapsed = Date.now() - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const current = start + (end - start) * progress;
            
            this.progressFill.style.width = current + '%';
            this.progressText.textContent = Math.round(current) + '%';
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        animate();
    }
    
    async loadExistingResults() {
        try {
            const response = await fetch('/api/ml/results');
            if (response.ok) {
                const results = await response.json();
                this.displayResults(results);
            }
        } catch (error) {
            console.log('No existing results found');
        }
    }
    
    displayResults(results) {
        this.resultsPanel.style.display = 'block';
        this.metricsPanel.style.display = 'block';
        this.featurePanel.style.display = 'block';
        
        const modelComparison = document.getElementById('modelComparison');
        const models = results.model_results;
        
        let html = '';
        for (const [modelName, metrics] of Object.entries(models)) {
            const r2Class = metrics.val_r2 > 0.8 ? 'excellent' : metrics.val_r2 > 0.6 ? 'good' : '';
            
            html += `
                <div class="model-card">
                    <h4>${modelName}</h4>
                    <div class="model-metric">
                        <span class="metric-label">Validation R²</span>
                        <span class="metric-value ${r2Class}">${metrics.val_r2.toFixed(4)}</span>
                    </div>
                    <div class="model-metric">
                        <span class="metric-label">Validation RMSE</span>
                        <span class="metric-value">${metrics.val_rmse.toFixed(4)}</span>
                    </div>
                    <div class="model-metric">
                        <span class="metric-label">Validation MAE</span>
                        <span class="metric-value">${metrics.val_mae.toFixed(4)}</span>
                    </div>
                    <div class="model-metric">
                        <span class="metric-label">Train R²</span>
                        <span class="metric-value">${metrics.train_r2.toFixed(4)}</span>
                    </div>
                </div>
            `;
        }
        
        modelComparison.innerHTML = html;
        
        this.createMetricsChart(results);
        this.createFeatureImportanceChart(results);
    }
    
    createMetricsChart(results) {
        const models = Object.keys(results.model_results);
        const valR2 = models.map(m => results.model_results[m].val_r2);
        const trainR2 = models.map(m => results.model_results[m].train_r2);
        
        const data = [
            {
                x: models,
                y: trainR2,
                name: 'Train R²',
                type: 'bar',
                marker: { color: '#6366f1' }
            },
            {
                x: models,
                y: valR2,
                name: 'Validation R²',
                type: 'bar',
                marker: { color: '#818cf8' }
            }
        ];
        
        const layout = {
            paper_bgcolor: '#0f0f0f',
            plot_bgcolor: '#0f0f0f',
            font: { color: '#e5e5e5' },
            xaxis: { gridcolor: '#252525' },
            yaxis: { 
                gridcolor: '#252525',
                title: 'R² Score',
                range: [0, 1]
            },
            barmode: 'group',
            margin: { t: 20 }
        };
        
        Plotly.newPlot('metricsChart', data, layout, {responsive: true});
    }
    
    createFeatureImportanceChart(results) {
        if (!results.feature_importance || results.feature_importance.length === 0) {
            return;
        }
        
        const topFeatures = results.feature_importance.slice(0, 10);
        const features = topFeatures.map(f => f.feature);
        const importance = topFeatures.map(f => f.importance);
        
        const data = [{
            x: importance,
            y: features,
            type: 'bar',
            orientation: 'h',
            marker: {
                color: importance,
                colorscale: 'Viridis',
                line: { color: '#818cf8', width: 1 }
            }
        }];
        
        const layout = {
            paper_bgcolor: '#0f0f0f',
            plot_bgcolor: '#0f0f0f',
            font: { color: '#e5e5e5' },
            xaxis: { 
                gridcolor: '#252525',
                title: 'Importance'
            },
            yaxis: { 
                gridcolor: '#252525',
                automargin: true
            },
            margin: { l: 150, t: 20 }
        };
        
        Plotly.newPlot('featureChart', data, layout, {responsive: true});
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new MLDashboard();
});
