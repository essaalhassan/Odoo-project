/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component, useState } from "@odoo/owl";
import { standardFieldProps } from "@web/views/fields/standard_field_props";
import { _t } from "@web/core/l10n/translation";
import { rpc } from "@web/core/network/rpc_service";

class AITextArea extends Component {
    static template = "project_ai_helper.AITextArea";
    static props = { ...standardFieldProps, section: String };

    setup() {
        this.state = useState({
            suggestions: [],
            loading: false,
            listening: false,
            questions: [],
            hint: "",
        });
    }

    async onAskAI(hint = "") {
        this.state.loading = true;
        const res = await rpc("/project_ai/suggest", {
            section: this.props.section,
            task_id: this.props.record.data.id,
            hint: hint || this.state.hint || "",
        });
        this.state.suggestions = res.suggestions || [];
        this.state.questions = res.questions || [];
        this.state.loading = false;
    }

    useSuggestion(text) {
        // إدراج مع إمكانية تعديل قبل الحفظ
        const current = (this.props.value || "").trim();
        const sep = current && !current.endsWith("\n") ? "\n" : "";
        this.props.update((current ? current + sep : "") + text);
    }

    startDictation() {
        const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SR) {
            alert(_t("المتصفح لا يدعم الإملاء الصوتي."));
            return;
        }
        const rec = new SR();
        rec.lang = "ar-SA";
        this.state.listening = true;
        rec.onresult = (e) => {
            const txt = e.results[0][0].transcript;
            const cur = this.props.value || "";
            this.props.update((cur ? (cur + " ") : "") + txt);
        };
        rec.onend = () => { this.state.listening = false; };
        rec.start();
    }
}

registry.category("fields").add("ai_textarea", AITextArea);
