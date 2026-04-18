// State & Constants
let gateAttempts = JSON.parse(localStorage.getItem('GATE_ATTEMPTS')) || [];
let targetScore = localStorage.getItem('GATE_TARGET') || 85;

// Interpolation map for marks -> rank
const rankInterpolation = [
    { m: 100, r: 1 },
    { m: 85, r: 10 },
    { m: 78, r: 700 },
    { m: 68, r: 3500 },
    { m: 58, r: 8000 },
    { m: 48, r: 18000 },
    { m: 38, r: 30000 },
    { m: 25, r: 60000 },
    { m: 0, r: 120000 }
];

// Topic map for basic mock distribution (Assuming CS for now)
const topicsMap = {
    "GA": [1,2,3,4,5,6,7,8,9,10],
    "Algorithms & DS": [11,12,13,24,25,26,45,46,47,48,49],
    "OS & Architecture": [14,15,20,38,39,50,51,52],
    "DBMS": [16,21,27,40,41,53,54],
    "Networks": [17,22,28,42,43,55,56,57],
    "TOC & Compilers": [18,29,30,44,58,59,60],
    "Maths & Logic": [19,23,31,32,33,34,35,36,37,61,62,63,64,65]
};

document.addEventListener('DOMContentLoaded', () => {
    initSPA();
    initMockDataIfNeeded();
    patchRenderResults();
    updateDashboard();
    setupPredictors();
    setupExport();
    
    // Set Target display
    document.getElementById('dash-target-score').innerText = targetScore;
});

// 1. Navigation & SPA
function switchView(viewId) {
    document.querySelectorAll('.spa-view').forEach(view => {
        view.style.display = 'none';
        view.classList.remove('active-view');
    });
    document.getElementById(viewId).style.display = 'block';
    document.getElementById(viewId).classList.add('active-view');
    
    document.querySelectorAll('.nav-btn').forEach(btn => {
        if(btn.dataset.view === viewId) btn.classList.add('active');
        else btn.classList.remove('active');
    });

    if(viewId === 'view-analytics') {
        renderAnalytics();
    } else if(viewId === 'view-predictions') {
        autoLoadPredictionMarks();
    }
}

function initSPA() {
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            switchView(e.target.dataset.view);
        });
    });
}

window.editTargetScore = function() {
    let newScore = prompt("Set your target GATE score out of 100:", targetScore);
    if(newScore && !isNaN(newScore)) {
        targetScore = parseFloat(newScore);
        localStorage.setItem('GATE_TARGET', targetScore);
        document.getElementById('dash-target-score').innerText = targetScore;
    }
}

// 2. Monkey Patch to Capture Original logic without modifying script.js
function patchRenderResults() {
    // Wait slightly to ensure script.js is loaded
    setTimeout(() => {
        const originalRender = window.renderResults;
        if(typeof originalRender === 'function') {
            window.renderResults = function(results) {
                // Let the original tool do its thing natively
                originalRender(results);
                
                // Now secretly save progress
                results.date = new Date().toISOString();
                gateAttempts.push(results);
                localStorage.setItem('GATE_ATTEMPTS', JSON.stringify(gateAttempts));
                
                updateDashboard();
                alert(`Analysis complete & saved to Dashboard! You scored ${results.totalScore.toFixed(2)}. Check the Analytics tab for detailed breakdowns.`);
            };
        } else {
            console.error("GATE Companion: Could not hook renderResults. Make sure script.js executes.");
        }
    }, 500);
}

// Ensure first-time visitors have basic trend line testing data
function initMockDataIfNeeded() {
    if(gateAttempts.length === 0) {
        // Let's populate fake data directly into their UI so they can see the features instantly
        console.log("Loading mock data for demonstration...");
        
        // Mock Test 1
        let mockQuestions1 = [];
        for(let i=1; i<=65; i++) {
            // Give 50% accuracy overall
            let earned = Math.random() > 0.5 ? (i <= 10 ? 1 : 2) : (i <= 10 ? -0.33 : -0.66);
            if(Math.random() > 0.8) earned = 0; // unattempted
            
            mockQuestions1.push({
                question_number: i,
                question_type: "MCQ",
                answer_key: "A",
                chosen_option: earned > 0 ? "A" : (earned === 0 ? null : "B"),
                marks: i <= 10 ? 1 : 2,
                earned_marks: earned,
                status: earned === 0 ? "Not Answered" : "Answered"
            });
        }
        
        let sum1 = mockQuestions1.reduce((a,b) => a + b.earned_marks, 0);
        let att1 = mockQuestions1.filter(q => q.chosen_option !== null);
        gateAttempts.push({
            questions: mockQuestions1,
            totalScore: sum1,
            totalAttempted: att1.length,
            totalPos: mockQuestions1.filter(q => q.earned_marks > 0).reduce((a,b) => a + b.earned_marks, 0),
            totalNeg: mockQuestions1.filter(q => q.earned_marks < 0).reduce((a,b) => a + b.earned_marks, 0),
            date: new Date(Date.now() - 86400000).toISOString()
        });

        // Mock Test 2 (Improvement)
        let mockQuestions2 = [];
        for(let i=1; i<=65; i++) {
            // Give 70% accuracy overall
            let earned = Math.random() > 0.3 ? (i <= 10 ? 1 : 2) : (i <= 10 ? -0.33 : -0.66);
            if(Math.random() > 0.9) earned = 0; // unattempted
            
            mockQuestions2.push({
                question_number: i,
                question_type: "MCQ",
                answer_key: "C",
                chosen_option: earned > 0 ? "C" : (earned === 0 ? null : "D"),
                marks: i <= 10 ? 1 : 2,
                earned_marks: earned,
                status: earned === 0 ? "Not Answered" : "Answered"
            });
        }
        
        let sum2 = mockQuestions2.reduce((a,b) => a + b.earned_marks, 0);
        let att2 = mockQuestions2.filter(q => q.chosen_option !== null);
        gateAttempts.push({
            questions: mockQuestions2,
            totalScore: sum2,
            totalAttempted: att2.length,
            totalPos: mockQuestions2.filter(q => q.earned_marks > 0).reduce((a,b) => a + b.earned_marks, 0),
            totalNeg: mockQuestions2.filter(q => q.earned_marks < 0).reduce((a,b) => a + b.earned_marks, 0),
            date: new Date().toISOString()
        });
        
        localStorage.setItem('GATE_ATTEMPTS', JSON.stringify(gateAttempts));
    }
}

// 3. Dashboard Updates
function updateDashboard() {
    if(gateAttempts.length === 0) return;
    
    const latest = gateAttempts[gateAttempts.length - 1];
    document.getElementById('dash-last-score').innerText = latest.totalScore.toFixed(2);
    
    let sum = 0;
    gateAttempts.forEach(a => sum += a.totalScore);
    document.getElementById('dash-avg-score').innerText = (sum / gateAttempts.length).toFixed(2);
    
    // Fake streak for motivation
    document.getElementById('dash-streak').innerText = Math.min(gateAttempts.length, 7) + " Days";
}

// 4. Analytics
let trendChartInstance = null;
let accuracyChartInstance = null;
let topicChartInstance = null;

function renderAnalytics() {
    const container = document.getElementById('analytics-content');
    const nodata = document.getElementById('analytics-no-data');
    if(gateAttempts.length === 0) {
        container.style.display = 'none';
        nodata.style.display = 'block';
        return;
    }
    
    container.style.display = 'block';
    nodata.style.display = 'none';
    
    const latest = gateAttempts[gateAttempts.length - 1];
    
    // Topic logic
    const topicStats = {};
    for(let topic in topicsMap) {
        topicStats[topic] = { attempted: 0, correct: 0, marks: 0.0, totalMarks: 0 };
    }
    
    let wrongAnswers = [];
    let correctCount = 0;
    let wrongCount = 0;
    let unattemptedCount = Math.max(0, 65 - latest.totalAttempted);
    
    latest.questions.forEach(q => {
        // Identify topic
        let qTopic = "General";
        for(let topic in topicsMap) {
            if(topicsMap[topic].includes(q.question_number)) qTopic = topic;
        }
        
        let earned = parseFloat(q.earned_marks);
        if(!topicStats[qTopic]) topicStats[qTopic] = { attempted: 0, correct: 0, marks: 0.0, totalMarks: 0 };
        
        topicStats[qTopic].totalMarks += parseFloat(q.marks);
        
        if (q.chosen_option !== null) {
            topicStats[qTopic].attempted++;
            if(earned > 0) {
                topicStats[qTopic].correct++;
                topicStats[qTopic].marks += earned;
                correctCount++;
            } else {
                topicStats[qTopic].marks += earned; // mostly negative
                if(earned < 0 || q.question_type !== 'NAT') wrongCount++;
                
                wrongAnswers.push({
                    qno: q.question_number,
                    topic: qTopic,
                    chosen: q.chosen_option,
                    correct: q.answer_key,
                    type: q.question_type
                });
            }
        }
    });

    // Sub-renders
    renderCharts(topicStats, correctCount, wrongCount, unattemptedCount);
    renderAiSuggestions(topicStats);
    renderErrorTables(topicStats, wrongAnswers);
}

function renderCharts(topicStats, correct, wrong, unattempted) {
    // 1. Trend Line
    const trendCtx = document.getElementById('trendChart').getContext('2d');
    if(trendChartInstance) trendChartInstance.destroy();
    
    const labels = gateAttempts.map((_, i) => `Test ${i+1}`);
    const data = gateAttempts.map(a => a.totalScore);
    
    trendChartInstance = new Chart(trendCtx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Marks out of 100',
                data: data,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                tension: 0.3,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: { y: { min: 0, max: 100 } }
        }
    });
    
    // 2. pie Chart
    const pieCtx = document.getElementById('accuracyChart').getContext('2d');
    if(accuracyChartInstance) accuracyChartInstance.destroy();
    accuracyChartInstance = new Chart(pieCtx, {
        type: 'doughnut',
        data: {
            labels: ['Correct', 'Incorrect', 'Unattempted'],
            datasets: [{
                data: [correct, wrong, unattempted],
                backgroundColor: ['#10b981', '#ef4444', '#64748b'],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', labels: { color: '#94a3b8' } }
            }
        }
    });

    // 3. Bar Chart
    const barCtx = document.getElementById('topicBarChart').getContext('2d');
    if(topicChartInstance) topicChartInstance.destroy();
    
    const topicLabels = Object.keys(topicStats);
    const accuracyData = topicLabels.map(t => {
        let st = topicStats[t];
        return st.attempted > 0 ? (st.correct / st.attempted)*100 : 0;
    });

    topicChartInstance = new Chart(barCtx, {
        type: 'bar',
        data: {
            labels: topicLabels,
            datasets: [{
                label: 'Accuracy %',
                data: accuracyData,
                backgroundColor: accuracyData.map(v => v >= 75 ? '#10b981' : (v >= 50 ? '#f59e0b' : '#ef4444'))
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { min: 0, max: 100 }
            },
            plugins: { legend: { display: false } }
        }
    });
}

function renderAiSuggestions(topicStats) {
    const list = document.getElementById('ai-suggestions-list');
    list.innerHTML = '';
    
    let items = [];
    for(let topic in topicStats) {
        let st = topicStats[topic];
        if (st.attempted < 2 && st.totalMarks > 1) {
            items.push( `<div class="ai-item medium"><h4>Missing Out on ${topic}</h4><p>You barely attempted questions here. Consider reading basic notes to pick up easy 1-mark questions.</p></div>` );
            continue;
        }
        
        let acc = st.attempted > 0 ? (st.correct / st.attempted)*100 : 0;
        if(acc < 50 && st.attempted >= 2) {
             items.push( `<div class="ai-item high"><h4>Critical: Focus on ${topic}</h4><p>Your accuracy is below 50% (${acc.toFixed(0)}%). Suggestion: Stop giving mocks for a day, revise ${topic} notes entirely, and solve last 5 years PYQs.</p></div>` );
        } else if(acc >= 50 && acc < 75) {
             items.push( `<div class="ai-item medium"><h4>Needs Polish: ${topic}</h4><p>You have ${acc.toFixed(0)}% accuracy. You know the concepts but are making silly mistakes. Practice 20 NAT questions on this topic.</p></div>` );
        }
    }
    
    if(items.length === 0) {
        items.push(`<div class="ai-item low"><h4>Excellent Performance</h4><p>Your accuracy is consistently above 75% for attempted topics. Keep practicing full-length tests.</p></div>`);
    }
    
    list.innerHTML = items.join('');
}

function renderErrorTables(topicStats, wrongAnswers) {
    // Topic table
    const topTbody = document.getElementById('topic-analysis-tbody');
    topTbody.innerHTML = '';
    for(let topic in topicStats) {
        let st = topicStats[topic];
        let acc = st.attempted > 0 ? (st.correct / st.attempted)*100 : 0;
        topTbody.innerHTML += `
            <tr>
                <td>${topic}</td>
                <td>${st.attempted}</td>
                <td><span style="color: ${acc>=75?'#10b981':(acc>=50?'#f59e0b':'#ef4444')}">${acc.toFixed(1)}%</span></td>
                <td>${st.marks.toFixed(2)}</td>
            </tr>
        `;
    }
    
    // Mistakes table
    const errTbody = document.getElementById('error-list-tbody');
    errTbody.innerHTML = '';
    if(wrongAnswers.length === 0) {
         errTbody.innerHTML = `<tr><td colspan="4" class="text-center">No mistakes found! Perfect.</td></tr>`;
    } else {
        wrongAnswers.slice(0, 15).forEach(w => { // show up to 15 mistakes locally
            let action = w.type === 'NAT' ? 'Check calculation. Did you do unit conversions right?' : 'Review conceptual logic. Check for trick statements (Not/Except).';
            errTbody.innerHTML += `
                <tr>
                    <td>Q.${w.qno} <span class="badge badge-neutral" style="font-size:0.6rem;">${w.topic}</span></td>
                    <td style="color:#ef4444">${w.chosen}</td>
                    <td style="color:#10b981">${w.correct}</td>
                    <td>${action}</td>
                </tr>
            `;
        });
    }
}

// 5. Predictors
function setupPredictors() {
    document.getElementById('predict-btn').addEventListener('click', () => {
        const marks = parseFloat(document.getElementById('pred-marks').value);
        const cat = document.getElementById('pred-category').value;
        if(isNaN(marks)) {
            alert('Please enter valid marks');
            return;
        }
        
        // 1. Calculate Rank via interpolation
        let rank = 100000;
        for(let i=0; i<rankInterpolation.length-1; i++) {
            let top = rankInterpolation[i];
            let bot = rankInterpolation[i+1];
            if(marks <= top.m && marks >= bot.m) {
                // interpolate
                let diffM = top.m - bot.m;
                let diffR = bot.r - top.r;
                let factor = (top.m - marks) / diffM;
                rank = top.r + Math.round(factor * diffR);
                break;
            }
        }
        if(marks > 100) rank = 1;
        
        document.getElementById('prediction-results').style.display = 'block';
        document.getElementById('pred-rank-display').innerText = rank;
        
        // 2. Generate generic lists based on rank & category (mocking realistic GATE cutoffs)
        let modifier = 1.0; // GEN
        if(cat === 'OBC') modifier = 1.5;
        if(cat === 'SC' || cat === 'ST') modifier = 3.5;
        
        let effectiveRank = rank / modifier; // Roughly adjust cutoffs 
        
        let clgHTML = '';
        if(effectiveRank < 300) {
            clgHTML = `
                <li><span style="color:#10b981">IIT Bombay (CSE)</span> <span class="badge badge-success">High Chance</span></li>
                <li><span style="color:#10b981">IISc Bangalore</span> <span class="badge badge-success">High Chance</span></li>
                <li><span style="color:#10b981">IIT Delhi</span> <span class="badge badge-success">High Chance</span></li>
            `;
        } else if(effectiveRank < 1200) {
            clgHTML = `
                <li><span style="color:#f59e0b">IIT Madras/Kanpur</span> <span class="badge badge-neutral">Borderline</span></li>
                <li><span style="color:#10b981">IIT Hyderabad</span> <span class="badge badge-success">High Chance</span></li>
                <li><span style="color:#10b981">Top NITs (Surathkal, Trichy)</span> <span class="badge badge-success">High Chance</span></li>
            `;
        } else if(effectiveRank < 3000) {
             clgHTML = `
                <li><span style="color:#10b981">New IITs (Patna, Ropar)</span> <span class="badge badge-success">High Chance</span></li>
                <li><span style="color:#10b981">Mid NITs</span> <span class="badge badge-success">High Chance</span></li>
                <li><span style="color:#f59e0b">IIIT Hyderabad / Bangalore</span> <span class="badge badge-neutral">Test based/Borderline</span></li>
            `;
        } else {
             clgHTML = `
                <li><span style="color:#10b981">State Govt Colleges</span> <span class="badge badge-success">High Chance</span></li>
                <li><span style="color:#f59e0b">Lower NITs</span> <span class="badge badge-neutral">Borderline</span></li>
                <li><span style="color:#ef4444">Old IITs</span> <span class="badge badge-danger">Tough</span></li>
            `;
        }
        document.getElementById('college-prob-list').innerHTML = clgHTML;
        
        let psuHTML = '';
        if(effectiveRank < 400) {
            psuHTML = `<li>ONGC, IOCL, PGCIL <span class="badge badge-success">Direct Call</span></li>`;
        } else if(effectiveRank < 1000) {
            psuHTML = `<li>BARC, DRDO (Score) <span class="badge badge-neutral">Possible Call</span></li><li>NTPC, GAIL <span class="badge badge-neutral">Borderline</span></li>`;
        } else {
            psuHTML = `<li>No Direct PSU Calls <span class="badge badge-danger">Tough</span></li><li>Prepare for State PSU written exams</li>`;
        }
        document.getElementById('psu-prob-list').innerHTML = psuHTML;
    });
}

function autoLoadPredictionMarks() {
    if(gateAttempts.length > 0) {
        const latest = gateAttempts[gateAttempts.length - 1];
        document.getElementById('pred-marks').value = latest.totalScore.toFixed(2);
    }
}

// PDF Export
function setupExport() {
    document.getElementById('export-pdf-btn').addEventListener('click', () => {
        const btn = document.getElementById('export-pdf-btn');
        btn.innerText = 'Capturing...';
        
        const content = document.getElementById('analytics-content');
        
        // Use html2canvas
        html2canvas(content, { scale: 2, background: '#0f172a' }).then(canvas => {
            const imgData = canvas.toDataURL('image/png');
            const pdf = new jspdf.jsPDF('p', 'mm', 'a4');
            const pdfWidth = pdf.internal.pageSize.getWidth();
            const pdfHeight = (canvas.height * pdfWidth) / canvas.width;
            
            pdf.addImage(imgData, 'PNG', 0, 0, pdfWidth, pdfHeight);
            pdf.save('GATE_Analytics_Report.pdf');
            btn.innerText = 'Generate PDF Report';
        });
    });
}
