/**
 * AnswerForm Component
 * 回答表单组件，用于医院回答检查问题
 */

class AnswerForm {
    constructor(questionId) {
        this.questionId = questionId;
        this.element = null;
        this.onSubmit = null;
    }

    /**
     * 创建回答表单元素
     * @returns {HTMLElement} 表单元素
     */
    create() {
        const form = document.createElement('div');
        form.className = 'answer-form';
        form.dataset.questionId = this.questionId;

        form.innerHTML = `
            <textarea placeholder="请输入您的回答（建议尽可能详细， providing 数据和案例）..."
                      class="answer-textarea"></textarea>
            <button type="button" class="btn btn-answer">提交回答</button>
        `;

        this.element = form;

        // 绑定事件
        const button = form.querySelector('.btn-answer');
        button.addEventListener('click', () => this.handleSubmit());

        return form;
    }

    /**
     * 获取回答文本
     * @returns {string} 回答文本
     */
    getAnswerText() {
        if (!this.element) return '';
        const textarea = this.element.querySelector('.answer-textarea');
        return textarea.value.trim();
    }

    /**
     * 设置回答文本
     * @param {string} text - 回答文本
     */
    setAnswerText(text) {
        if (!this.element) return;
        const textarea = this.element.querySelector('.answer-textarea');
        textarea.value = text;
    }

    /**
     * 显示表单
     */
    show() {
        if (this.element) {
            this.element.classList.add('show');
        }
    }

    /**
     * 隐藏表单
     */
    hide() {
        if (this.element) {
            this.element.classList.remove('show');
        }
    }

    /**
     * 清空表单
     */
    clear() {
        if (this.element) {
            const textarea = this.element.querySelector('.answer-textarea');
            textarea.value = '';
        }
    }

    /**
     * 处理提交
     */
    handleSubmit() {
        const answerText = this.getAnswerText();
        if (!answerText) {
            alert('请输入回答内容');
            return;
        }

        if (this.onSubmit) {
            this.onSubmit(answerText);
        }
    }

    /**
     * 设置提交回调
     * @param {function} callback - 回调函数，参数为回答文本
     */
    setSubmitCallback(callback) {
        this.onSubmit = callback;
    }

    /**
     * 显示加载状态
     * @param {boolean} isLoading - 是否加载中
     */
    setLoading(isLoading) {
        if (!this.element) return;
        const button = this.element.querySelector('.btn-answer');
        if (isLoading) {
            button.textContent = '提交中...';
            button.disabled = true;
        } else {
            button.textContent = '提交回答';
            button.disabled = false;
        }
    }

    /**
     * 显示错误消息
     * @param {string} message - 错误消息
     */
    showError(message) {
        if (!this.element) return;
        const button = this.element.querySelector('.btn-answer');
        button.textContent = '提交失败，点击重试';
        button.disabled = false;
        alert(message);
    }

    /**
     * 显示成功状态
     */
    showSuccess() {
        if (!this.element) return;
        const button = this.element.querySelector('.btn-answer');
        button.textContent = '回答已提交';
        button.disabled = true;
    }
}

// 导出
export default AnswerForm;
