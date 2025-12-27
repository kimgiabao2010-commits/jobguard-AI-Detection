// Enhanced comparison display script  
// Add this to index.html or include as separate file

// Override the displayComparisonResults function
function displayComparisonResults(data) {
    const tfidf = data.standard_performance.tfidf;
    const fasttext = data.standard_performance.fasttext;

    // Show sections
    document.getElementById('metrics-section').style.display = 'block';
    const conclusionSection = document.getElementById('conclusion-section');
    if (conclusionSection) {
        conclusionSection.style.display = 'block';
    }

    // Display ALL 6 metrics
    const metricsGrid = document.getElementById('all-metrics-grid') || document.getElementById('metrics-grid');
    const metrics = [
        { name: 'Accuracy', tfidf: tfidf.accuracy, fasttext: fasttext.accuracy, unit: '%' },
        { name: 'Precision', tfidf: tfidf.precision, fasttext: fasttext.precision, unit: '%' },
        { name: 'Recall', tfidf: tfidf.recall, fasttext: fasttext.recall, unit: '%' },
        { name: 'F1-Score', tfidf: tfidf.f1_score, fasttext: fasttext.f1_score, unit: '%' },
        { name: 'Speed', tfidf: tfidf.time_per_message_ms, fasttext: fasttext.time_per_message_ms, unit: 'ms', lower_is_better: true },
        { name: 'Edge Cases', tfidf: data.edge_cases.tfidf_accuracy, fasttext: data.edge_cases.fasttext_accuracy, unit: '%' }
    ];

    metricsGrid.innerHTML = metrics.map(m => {
        const tfidfVal = m.unit === '%' ? (m.tfidf * 100).toFixed(2) : m.tfidf.toFixed(2);
        const fasttextVal = m.unit === '%' ? (m.fasttext * 100).toFixed(2) : m.fasttext.toFixed(2);

        // Determine winner
        let winner = '';
        if (m.lower_is_better) {
            winner = m.tfidf < m.fasttext ? 'tfidf' : 'fasttext';
        } else {
            winner = m.tfidf > m.fasttext ? 'tfidf' : 'fasttext';
        }

        return `
            <div class="metric-card">
                <div class="metric-name">${m.name}</div>
                <div class="metric-comparison">
                    <span class="metric-value tfidf" style="font-weight: ${winner === 'tfidf' ? '900' : '600'}">
                        ${tfidfVal}${m.unit}
                        ${winner === 'tfidf' ? ' 🏆' : ''}
                    </span>
                    <span style="color: var(--text-muted);">vs</span>
                    <span class="metric-value fasttext" style="font-weight: ${winner === 'fasttext' ? '900' : '600'}">
                        ${fasttextVal}${m.unit}
                        ${winner === 'fasttext' ? ' 🏆' : ''}
                    </span>
                </div>
            </div>
        `;
    }).join('');

    // Generate and display conclusion
    const conclusion = generateConclusion(data);
    const conclusionContent = document.getElementById('conclusion-content');
    if (conclusionContent) {
        conclusionContent.innerHTML = conclusion;
    }
}

function generateConclusion(data) {
    const tfidf = data.standard_performance.tfidf;
    const fasttext = data.standard_performance.fasttext;

    // Determine winners for each metric
    const accuracyWinner = fasttext.accuracy > tfidf.accuracy ? 'FastText' : 'TF-IDF';
    const precisionWinner = fasttext.precision > tfidf.precision ? 'FastText' : 'TF-IDF';
    const recallWinner = fasttext.recall > tfidf.recall ? 'FastText' : 'TF-IDF';
    const f1Winner = fasttext.f1_score > tfidf.f1_score ? 'FastText' : 'TF-IDF';
    const speedWinner = tfidf.time_per_message_ms < fasttext.time_per_message_ms ? 'TF-IDF' : 'FastText';
    const edgeWinner = data.edge_cases.fasttext_accuracy > data.edge_cases.tfidf_accuracy ? 'FastText' : 'TF-IDF';

    // Count total wins
    const fasttextWins = [accuracyWinner, precisionWinner, recallWinner, f1Winner, edgeWinner].filter(w => w === 'FastText').length;
    const tfidfWins = [accuracyWinner, precisionWinner, recallWinner, f1Winner, speedWinner, edgeWinner].filter(w => w === 'TF-IDF').length;

    const overallWinner = fasttextWins > tfidfWins ? 'FastText' : 'TF-IDF';
    const winnerColor = overallWinner === 'FastText' ? 'var(--cosmic-pink)' : 'var(--cosmic-blue)';

    return `
        <div style="margin-bottom: 20px;">
            <div style="font-size: 28px; font-weight: 800; color: ${winnerColor}; margin-bottom: 12px;">
                🏆 Winner: ${overallWinner}
            </div>
            <div style="color: var(--text-secondary); font-size: 15px;">
                ${overallWinner} thắng ${overallWinner === 'FastText' ? fasttextWins : tfidfWins}/6 metrics
            </div>
        </div>
        
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-top: 24px;">
            <div style="padding: 16px; background: rgba(59, 130, 246, 0.1); border: 1px solid rgba(59, 130, 246, 0.2); border-radius: 12px;">
                <div style="font-size: 12px; color: var(--text-muted); margin-bottom: 6px;">🎯 Accuracy</div>
                <div style="font-weight: 700; font-size: 16px; color: ${accuracyWinner === 'FastText' ? 'var(--cosmic-pink)' : 'var(--cosmic-blue)'};">${accuracyWinner}</div>
            </div>
            <div style="padding: 16px; background: rgba(236, 72, 153, 0.1); border: 1px solid rgba(236, 72, 153, 0.2); border-radius: 12px;">
                <div style="font-size: 12px; color: var(--text-muted); margin-bottom: 6px;">⚡ Speed</div>
                <div style="font-weight: 700; font-size: 16px; color: ${speedWinner === 'FastText' ? 'var(--cosmic-pink)' : 'var(--cosmic-blue)'};">${speedWinner}</div>
            </div>
            <div style="padding: 16px; background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.2); border-radius: 12px;">
                <div style="font-size: 12px; color: var(--text-muted); margin-bottom: 6px;">🔥 Edge Cases</div>
                <div style="font-weight: 700; font-size: 16px; color: ${edgeWinner === 'FastText' ? 'var(--cosmic-pink)' : 'var(--cosmic-blue)'};">${edgeWinner}</div>
            </div>
             <div style="padding: 16px; background: rgba(139, 92, 246, 0.1); border: 1px solid rgba(139, 92, 246, 0.2); border-radius: 12px;">
                <div style="font-size: 12px; color: var(--text-muted); margin-bottom: 6px;">📊 Precision</div>
                <div style="font-weight: 700; font-size: 16px; color: ${precisionWinner === 'FastText' ? 'var(--cosmic-pink)' : 'var(--cosmic-blue)'};">${precisionWinner}</div>
            </div>
            <div style="padding: 16px; background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.2); border-radius: 12px;">
                <div style="font-size: 12px; color: var(--text-muted); margin-bottom: 6px;">📈 Recall</div>
                <div style="font-weight: 700; font-size: 16px; color: ${recallWinner === 'FastText' ? 'var(--cosmic-pink)' : 'var(--cosmic-blue)'};">${recallWinner}</div>
            </div>
            <div style="padding: 16px; background: rgba(6, 182, 212, 0.1); border: 1px solid rgba(6, 182, 212, 0.2); border-radius: 12px;">
                <div style="font-size: 12px; color: var(--text-muted); margin-bottom: 6px;">⭐ F1-Score</div>
                <div style="font-weight: 700; font-size: 16px; color: ${f1Winner === 'FastText' ? 'var(--cosmic-pink)' : 'var(--cosmic-blue)'};">${f1Winner}</div>
            </div>
        </div>
        
        <div style="margin-top: 24px; padding: 20px; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 16px;">
            <div style="font-weight: 700; margin-bottom: 12px; color: var(--text-primary); font-size: 16px;">💡 Khuyến nghị:</div>
            <div style="color: var(--text-secondary); font-size: 14px; line-height: 1.8;">
                ${overallWinner === 'FastText' ?
            `✅ <strong>FastText</strong> xử lý tốt hơn với <strong>teencode, typos</strong> và từ chưa gặp<br>
                     ✅ <strong>Accuracy cao hơn</strong> (${(fasttext.accuracy * 100).toFixed(2)}% vs ${(tfidf.accuracy * 100).toFixed(2)}%) nhờ word embeddings<br>
                     ✅ <strong>Edge cases tốt hơn</strong> (${(data.edge_cases.fasttext_accuracy * 100).toFixed(1)}% vs ${(data.edge_cases.tfidf_accuracy * 100).toFixed(1)}%)<br><br>
                     → <strong style="color: var(--cosmic-pink);">🎯 Khuyến nghị: Dùng FastText cho production</strong>` :
            `✅ <strong>TF-IDF</strong> nhanh hơn (${tfidf.time_per_message_ms.toFixed(2)}ms vs ${fasttext.time_per_message_ms.toFixed(2)}ms)<br>
                     ✅ <strong>Đơn giản hơn</strong> và dễ deploy<br>
                     ✅ Phù hợp khi cần tốc độ xử lý cao<br><br>
                     → <strong style="color: var(--cosmic-blue);">🎯 Khuyến nghị: TF-IDF đủ tốt cho bài toán này</strong>`
        }
            </div>
        </div>
    `;
}

console.log('✅ Enhanced comparison display loaded');
