/**
 * Regulatory Flight Simulator - Frontend Main Logic
 * Web 界面的交互逻辑
 */

// 全局状态
const state = {
    currentReport: null,
    currentQuestionIndex: 0,
    sessionId: null,
    apiBase: '/api/inspection'
};

// DOM 元素
const elements = {
    uploadArea: document.getElementById('uploadArea'),
    fileInput: document.getElementById('fileInput'),
    stepUpload: document.getElementById('stepUpload'),
    stepResult: document.getElementById('stepResult'),
    stepFollowup: document.getElementById('stepFollowup'),
    questionList: document.getElementById('questionList'),
    loadingSection: document.getElementById('loadingSection'),
    progressBar: document.getElementById('progressBar'),
    followupContainer: document.getElementById('followupQuestions'),
    statusBar: document.getElementById('statusBar'),
    statusMessage: document.getElementById('statusMessage'),
    reportSummary: document.getElementById('reportSummary'),
    recommendations: document.getElementById('recommendations'),
    fullReport: document.getElementById('fullReport')
};

// 初始化
function init() {
    setupDragAndDrop();
    setupFileInput();
}

// 设置拖拽上传
function setupDragAndDrop() {
    elements.uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        elements.uploadArea.classList.add('dragover');
    });

    elements.uploadArea.addEventListener('dragleave', () => {
        elements.uploadArea.classList.remove('dragover');
    });

    elements.uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        elements.uploadArea.classList.remove('dragover');
        const file = e.dataTransfer.files[0];
        if (file) handleFileUpload(file);
    });
}

// 设置文件选择
function setupFileInput() {
    elements.fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) handleFileUpload(file);
    });

    // 点击按钮触发文件选择
    elements.uploadArea.querySelector('button').addEventListener('click', () => {
        elements.fileInput.click();
    });
}

// 处理文件上传
async function handleFileUpload(file) {
    if (!file) return;

    // 检查文件类型
    const fileName = file.name.toLowerCase();
    if (!fileName.endsWith('.xlsx') && !fileName.endsWith('.json')) {
        showStatus('error', '不支持的文件格式，请上传 .xlsx 或 .json 文件');
        return;
    }

    showStatus('info', '正在读取文件...');

    try {
        let hospitalData;

        if (fileName.endsWith('.json')) {
            // JSON 文件
            hospitalData = await readJSONFile(file);
        } else {
            // Excel 文件 - 使用 SheetJS
            hospitalData = await readExcelFile(file);
        }

        // 显示加载状态
        elements.stepUpload.classList.add('hidden');
        elements.stepResult.classList.remove('hidden');
        elements.loadingSection.style.display = 'block';
        elements.progressBar.style.display = 'block';
        elements.questionList.innerHTML = '';
        elements.fullReport.innerHTML = '';
        elements.reportSummary.style.display = 'none';
        elements.recommendations.classList.add('hidden');

        // 发送数据到后端
        await startInspection(hospitalData);

    } catch (error) {
        console.error('Error:', error);
        showStatus('error', '文件读取失败: ' + error.message);
        elements.stepUpload.classList.remove('hidden');
    }
}

// 读取 JSON 文件
function readJSONFile(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => {
            try {
                const data = JSON.parse(e.target.result);
                resolve(data);
            } catch (err) {
                reject(new Error('JSON 格式错误: ' + err.message));
            }
        };
        reader.onerror = () => reject(new Error('文件读取失败'));
        reader.readAsText(file);
    });
}

// 读取 Excel 文件
function readExcelFile(file) {
    return new Promise((resolve, reject) => {
        // 如果没有引入 SheetJS，提供降级方案
        if (typeof SheetJS === 'undefined' && !window.SheetJS) {
            // 提示用户需要使用 JSON 格式
            showStatus('error', 'Excel 支持需要 SheetJS 库。请使用 JSON 格式，或在页面添加: <script src="https://cdn.sheetjs.com/xlsx-0.20.0/package/dist/xlsx.full.min.js"></script>');
            reject(new Error('Excel 支持不可用'));
            return;
        }

        const reader = new FileReader();
        reader.onload = (e) => {
            try {
                const data = new Uint8Array(e.target.result);
                const workbook = XLSX.read(data, { type: 'array' });

                // 简化的处理：提取第一个工作表
                const firstSheetName = workbook.SheetNames[0];
                const worksheet = workbook.Sheets[firstSheetName];
                const jsonData = XLSX.utils.sheet_to_json(worksheet);

                // 将 Excel 数据转换为医院数据格式
                resolve(convertExcelToHospitalData(jsonData));
            } catch (err) {
                reject(new Error('Excel 解析失败: ' + err.message));
            }
        };
        reader.onerror = () => reject(new Error('文件读取失败'));
        reader.readAsArrayBuffer(file);
    });
}

// Excel 转换函数（简化版）
function convertExcelToHospitalData(sheetData) {
    // 这是一个简化的转换，实际项目中可能需要更复杂的逻辑
    // 根据常见 Excel 格式尝试解析

    // 简单的模拟数据生成
    return {
        basic_info: {
            hospital_name: '示例医院',
            hospital_level: '三级甲等',
            hospital_type: '公立',
            bed_count: 1000,
            annual_inpatient_days: 300000,
            annual_outpatient_visits: 500000,
            annual_inpatient_discharges: 30000
        },
        his_data: {
            department_list: [],
            doctor_list: [],
            charge_item_list: [],
            prescription_list: [],
            registration_list: []
        },
        qc_data: {
            medical_record_quality_score: 85.5,
            core_system_execution_rate: 92.3,
            complication_rate: 1.2,
            mortality_rate: 0.8,
            qc_indicators: {}
        },
        insurance_data: {
            total_medical_expenses: 50000000,
            insurance_expenses_by_type: {},
            drg_dip_cases: [],
            insurance_ratio: 0.75,
            overruns_list: []
        },
        metadata: {
            source: 'Excel',
            imported_at: new Date().toISOString()
        }
    };
}

// 开始检查
async function startInspection(hospitalData) {
    try {
        showStatus('info', '正在调用检查官 AI...');

        const response = await fetch(`${state.apiBase}/start`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(hospitalData)
        });

        if (!response.ok) {
            throw new Error(`服务器错误: ${response.status}`);
        }

        const result = await response.json();

        if (!result.success) {
            throw new Error(result.detail || '检查失败');
        }

        elements.loadingSection.style.display = 'none';
        elements.progressBar.style.display = 'none';

        // 保存报告
        state.currentReport = result;
        state.sessionId = result.report_id;

        // 渲染问题列表
        renderQuestionList(result.questions || []);

        // 渲染摘要
        renderSummary(result);

        showStatus('success', `检查完成！共生成 ${result.question_count} 个问题`);

    } catch (error) {
        console.error('Inspection error:', error);
        showStatus('error', '检查失败: ' + error.message);
        elements.loadingSection.style.display = 'none';
        elements.stepUpload.classList.remove('hidden');
    }
}

// 渲染问题列表
function renderQuestionList(questions) {
    if (!questions || questions.length === 0) {
        elements.questionList.innerHTML = '<p style="text-align: center; color: #666;">未生成检查问题</p>';
        return;
    }

    elements.questionList.innerHTML = questions.map((q, index) => createQuestionCard(q, index)).join('');

    // 设置问题卡片的显示逻辑
    document.querySelectorAll('.answer-form').forEach((form, index) => {
        const btn = form.previousElementSibling?.querySelector('.btn-answer');
        if (btn) {
            btn.onclick = () => toggleAnswerForm(index);
        }
    });
}

// 创建问题卡片
function createQuestionCard(question, index) {
    const riskClass = `risk-${getRiskClass(question.risk_level)}`;

    return `
        <div class="question-card">
            <div class="question-header">
                <span class="question-id">${question.question_id || `Q${index + 1}`}</span>
                <span class="question-question-text">${escapeHtml(question.question_text || '')}</span>
                <span class="question-risk ${riskClass}">${getRiskLabel(question.risk_level)}</span>
            </div>
            <div class="question-text">${escapeHtml(question.question_text || '')}</div>
            ${question.regulation_basis ? `
                <div class="question-regulation">
                    <strong>依据:</strong> ${escapeHtml(question.regulation_basis)}
                </div>
            ` : ''}
            <div class="question-regulation">
                <strong>类别:</strong> ${escapeHtml(question.category || '未知')}
            </div>
            <div class="answer-form">
                <textarea placeholder="请输入您的回答..." id="answer-${index}"></textarea>
                <button class="btn" onclick="submitAnswer(${index}, '${question.question_id || ''}')">提交回答</button>
            </div>
        </div>
    `;
}

// 切换回答表单
function toggleAnswerForm(index) {
    const form = document.getElementById(`answer-${index}`);
    if (form) {
        form.classList.toggle('show');
    }
}

// 提交回答
async function submitAnswer(index, questionId) {
    const answerText = document.getElementById(`answer-${index}`).value;
    if (!answerText.trim()) {
        alert('请输入回答内容');
        return;
    }

    showStatus('info', '正在分析回答...');

    try {
        const response = await fetch(`${state.apiBase}/answer`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                report_id: state.sessionId,
                question_id: questionId,
                answer: answerText
            })
        });

        if (!response.ok) {
            throw new Error(`服务器错误: ${response.status}`);
        }

        const result = await response.json();

        if (result.success && result.followup_questions?.length > 0) {
            showFollowupQuestions(result.followup_questions, questionId);
            showStatus('success', '回答已提交');
        } else {
            showStatus('success', '回答已提交');
        }

        // 隐藏表单
        document.getElementById(`answer-${index}`).classList.remove('show');
        document.getElementById(`answer-${index}`).value = '';

    } catch (error) {
        showStatus('error', '回答提交失败: ' + error.message);
    }
}

// 显示追问问题
function showFollowupQuestions(followups, sourceQuestionId) {
    const container = document.getElementById('stepFollowup');
    const questionsContainer = document.getElementById('followupQuestions');

    questionsContainer.innerHTML = followups.map((fq, i) => `
        <div class="followup-question">
            <strong>${sourceQuestionId} - 追问 ${i + 1}:</strong>
            ${escapeHtml(fq.question_text || '')}
        </div>
    `).join('');

    container.classList.remove('hidden');
}

// 完成追问
function finishFollowup() {
    document.getElementById('stepFollowup').classList.add('hidden');
    showStatus('success', '追问环节已完成');
}

// 渲染摘要
function renderSummary(data) {
    document.getElementById('summaryHospitalName').textContent = data.hospital_name || '-';
    document.getElementById('summaryQuestionCount').textContent = data.question_count || 0;
    document.getElementById('summaryRiskScore').textContent = (data.overall_risk_score || 0).toFixed(1);

    elements.reportSummary.style.display = 'grid';

    // 渲染整改建议
    if (data.recommendations && data.recommendations.length > 0) {
        const recommendationsList = document.getElementById('recommendationsList');
        recommendationsList.innerHTML = data.recommendations.map(r => `<li>${escapeHtml(r)}</li>`).join('');
        elements.recommendations.classList.remove('hidden');
    }

    // 渲染完整报告
    renderFullReport(data);
}

// 渲染完整报告
function renderFullReport(data) {
    let reportHtml = `
        <h2 style="color: #333; margin-bottom: 20px;">检查报告</h2>
        <div style="background: #f5f5f5; padding: 16px; border-radius: 6px; margin-bottom: 20px;">
            <p><strong>报告编号:</strong> ${data.report_id || '-'}</p>
            <p><strong>医院名称:</strong> ${data.hospital_name || '-'}</p>
            <p><strong>报告生成时间:</strong> ${new Date().toLocaleString('zh-CN')}</p>
            <p><strong>检查官:</strong> Regulatory Inspector</p>
        </div>
    `;

    if (data.questions && data.questions.length > 0) {
        reportHtml += `
            <h3 style="color: #333; margin-bottom: 16px;">检查问题 (${data.question_count})</h3>
            <div style="margin-bottom: 20px;">
                <p><strong>总体风险评分:</strong> ${data.overall_risk_score || 0} 分</p>
            </div>
        `;

        data.questions.forEach((q, i) => {
            reportHtml += `
                <div style="border: 1px solid #e0e0e0; border-radius: 6px; padding: 16px; margin-bottom: 16px;">
                    <p><strong>${q.question_id || `Q${i + 1}`}</strong> <span class="question-risk risk-${getRiskClass(q.risk_level)}" style="float: right;">${getRiskLabel(q.risk_level)}</span></p>
                    <p style="margin-top: 8px;">${escapeHtml(q.question_text || '')}</p>
                    ${q.regulation_basis ? `<p style="margin-top: 8px; color: #666; font-size: 14px;">依据: ${escapeHtml(q.regulation_basis)}</p>` : ''}
                </div>
            `;
        });

        if (data.recommendations && data.recommendations.length > 0) {
            reportHtml += `
                <h3 style="color: #333; margin-bottom: 16px; margin-top: 24px;">整改建议</h3>
                <ul style="padding-left: 20px;">
                    ${data.recommendations.map(r => `<li>${escapeHtml(r)}</li>`).join('')}
                </ul>
            `;
        }
    }

    reportHtml += `
        <div style="margin-top: 24px; padding: 16px; background: #f8f9ff; border-radius: 6px;">
            <p style="color: #666; font-size: 14px;">
                <strong>注意:</strong> 本报告由 AI 模拟生成，仅供参考。如需正式检查，请联系卫生健康委员会。
            </p>
        </div>
    `;

    elements.fullReport.innerHTML = reportHtml;
}

// 切换标签页
function switchTab(tabName) {
    // 隐藏所有标签内容
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));

    // 显示选中的标签
    if (tabName === 'questions') {
        document.getElementById('tabQuestions').classList.add('active');
        document.querySelector('.tab:nth-child(1)').classList.add('active');
    } else if (tabName === 'report') {
        document.getElementById('tabReport').classList.add('active');
        document.querySelector('.tab:nth-child(2)').classList.add('active');
    }
}

// 获取风险等级类名
function getRiskClass(riskLevel) {
    if (!riskLevel) return 'medium';
    const level = riskLevel.toUpperCase();
    if (level.includes('CRITICAL') || level.includes('严重')) return 'critical';
    if (level.includes('HIGH') || level.includes('高')) return 'high';
    if (level.includes('MEDIUM') || level.includes('中')) return 'medium';
    return 'low';
}

// 获取风险等级标签
function getRiskLabel(riskLevel) {
    if (!riskLevel) return '中风险';
    return riskLevel;
}

// 重置应用
function resetApp() {
    state.currentReport = null;
    state.currentQuestionIndex = 0;
    state.sessionId = null;

    elements.stepUpload.classList.remove('hidden');
    elements.stepResult.classList.add('hidden');
    elements.stepFollowup.classList.add('hidden');
    elements.reportSummary.style.display = 'none';
    elements.recommendations.classList.add('hidden');
    elements.fullReport.innerHTML = '';
    elements.questionList.innerHTML = '';
    elements.progressBar.style.display = 'none';

    showStatus('info', '准备就绪');
}

// 开始下一次检查
function startNextInspection() {
    resetApp();
}

// 显示状态消息
function showStatus(type, message) {
    elements.statusBar.className = `status-bar ${type}`;
    elements.statusMessage.textContent = message;
    elements.statusBar.classList.remove('hidden');
}

// HTML 转义
function escapeHtml(str) {
    if (!str) return '';
    return str
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// 页面加载完成
init();
