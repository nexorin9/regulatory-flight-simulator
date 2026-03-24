/**
 * RiskBadge Component
 * 风险标签组件，用于显示风险等级
 */

const RISK_LEVELS = {
    LOW: { label: '低风险', color: '#059669', bgColor: '#d1fae5', order: 1 },
    MEDIUM: { label: '中风险', color: '#2563eb', bgColor: '#dbeafe', order: 2 },
    HIGH: { label: '高风险', color: '#d97706', bgColor: '#fef3c7', order: 3 },
    CRITICAL: { label: '严重风险', color: '#dc2626', bgColor: '#fee2e2', order: 4 }
};

class RiskBadge {
    constructor(riskLevel) {
        this.riskLevel = riskLevel;
    }

    /**
     * 获取风险等级配置
     * @param {string} riskLevel - 风险等级
     * @returns {object} 风险等级配置
     */
    static getRiskConfig(riskLevel) {
        if (!riskLevel) return RISK_LEVELS.MEDIUM;

        const level = riskLevel.toUpperCase();
        if (level.includes('CRITICAL') || level.includes('严重')) return RISK_LEVELS.CRITICAL;
        if (level.includes('HIGH') || level.includes('高')) return RISK_LEVELS.HIGH;
        if (level.includes('MEDIUM') || level.includes('中')) return RISK_LEVELS.MEDIUM;
        return RISK_LEVELS.LOW;
    }

    /**
     * 渲染风险标签
     * @param {boolean} showIcon - 是否显示图标
     * @returns {string} HTML 字符串
     */
    render(showIcon = true) {
        const config = RiskBadge.getRiskConfig(this.riskLevel);
        const icon = showIcon ? this.getIcon(config.label) : '';

        return `
            <span class="risk-badge risk-${config.label}" style="
                background: ${config.bgColor};
                color: ${config.color};
                padding: 4px 12px;
                border-radius: 12px;
                font-size: 12px;
                font-weight: bold;
                display: inline-flex;
                align-items: center;
                gap: 4px;
            ">
                ${icon}
                ${config.label}
            </span>
        `;
    }

    /**
     * 获取风险等级对应的图标
     * @param {string} label - 风险等级标签
     * @returns {string} 图标 SVG 字符串
     */
    getIcon(label) {
        switch (label) {
            case '低风险':
                return '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22c5.523 0 10-4.477 10-10S17.523 2 12 2 2 6.477 2 12s4.477 10 10 10z"/><path d="m9 12 2 2 4-4"/></svg>';
            case '中风险':
                return '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>';
            case '高风险':
                return '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>';
            case '严重风险':
                return '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>';
            default:
                return '';
        }
    }

    /**
     * 获取风险等级顺序（用于排序）
     * @returns {number} 风险等级顺序
     */
    getOrder() {
        return RiskBadge.getRiskConfig(this.riskLevel).order;
    }

    /**
     * 比较两个风险等级
     * @param {string} other - 另一个风险等级
     * @returns {number} -1: 低于, 0: 相等, 1: 高于
     */
    compareTo(other) {
        const thisOrder = this.getOrder();
        const otherOrder = RiskBadge.getRiskConfig(other).order;
        return thisOrder - otherOrder;
    }

    /**
     * 判断是否为高风险（包括高风险和严重风险）
     * @returns {boolean}
     */
    isHighRisk() {
        const config = RiskBadge.getRiskConfig(this.riskLevel);
        return config.order >= 3;
    }

    /**
     * 判断是否为严重风险
     * @returns {boolean}
     */
    isCriticalRisk() {
        const config = RiskBadge.getRiskConfig(this.riskLevel);
        return config.order === 4;
    }
}

// 导出
export default RiskBadge;
