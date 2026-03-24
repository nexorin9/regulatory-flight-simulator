/**
 * QuestionCard Component
 * 问题卡片组件，用于显示检查问题
 */

class QuestionCard {
    constructor(question, index) {
        this.question = question;
        this.index = index;
        this.eventListeners = [];
    }

    /**
     * 渲染问题卡片 HTML
     * @returns {string} HTML 字符串
     */
    render() {
        const riskClass = this.getRiskClass(this.question.risk_level);

        return `
            <div class="question-card" data-question-id="${this.question.question_id}">
                <div class="question-header">
                    <span class="question-id">${this.question.question_id || `Q${this.index + 1}`}</span>
                    <span class="question-risk ${riskClass}">${this.getRiskLabel(this.question.risk_level)}</span>
                </div>
                <div class="question-text">${this.escapeHtml(this.question.question_text || '')}</div>
                ${this.question.regulation_basis ? `
                    <div class="question-regulation">
                        <strong>依据:</strong> ${this.escapeHtml(this.question.regulation_basis)}
                    </div>
                ` : ''}
                <div class="question-regulation">
                    <strong>类别:</strong> ${this.escapeHtml(this.question.category || '未知')}
                </div>
                <div class="question-regulation">
                    <strong>上下文:</strong> ${this.escapeHtml(this.question.context || '系统生成')}
                </div>
            </div>
        `;
    }

    /**
     * 获取风险等级 CSS 类名
     * @param {string} riskLevel - 风险等级
     * @returns {string} CSS 类名
     */
    getRiskClass(riskLevel) {
        if (!riskLevel) return 'risk-medium';
        const level = riskLevel.toUpperCase();
        if (level.includes('CRITICAL') || level.includes('严重')) return 'risk-critical';
        if (level.includes('HIGH') || level.includes('高')) return 'risk-high';
        if (level.includes('MEDIUM') || level.includes('中')) return 'risk-medium';
        return 'risk-low';
    }

    /**
     * 获取风险等级标签
     * @param {string} riskLevel - 风险等级
     * @returns {string} 风险等级标签
     */
    getRiskLabel(riskLevel) {
        if (!riskLevel) return '中风险';
        return riskLevel;
    }

    /**
     * HTML 转义
     * @param {string} str - 输入字符串
     * @returns {string} 转义后的字符串
     */
    escapeHtml(str) {
        if (!str) return '';
        return str
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
    }

    /**
     * 绑定事件监听器
     * @param {string} event - 事件类型
     * @param {function} callback - 回调函数
     */
    on(event, callback) {
        this.eventListeners.push({ event, callback });
    }

    /**
     * 触发事件
     * @param {string} event - 事件类型
     * @param {...any} args - 参数
     */
    emit(event, ...args) {
        this.eventListeners.filter(l => l.event === event)
            .forEach(l => l.callback(...args));
    }
}

// 导出
export default QuestionCard;
