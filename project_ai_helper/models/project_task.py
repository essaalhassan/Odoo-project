# from odoo import api, fields, models, _
# from odoo.exceptions import ValidationError

# SECTION_HELP = {
#     "desc": _("اكتب الهدف ونطاق المهمة."),
#     "reqs": _("قائمة بالمتطلبات الفنية والتنظيمية."),
#     "atts": _("وصف موجز للمرفقات أو روابطها (الملفات نفسها تُرفق من الشاتّر كالعادة)."),
#     "needs": _("الاحتياجات والموارد والتكلفة التقديرية."),
#     "client": _("بيانات العميل (اختياري)."),
# }

# class ProjectTask(models.Model):
#     _inherit = "project.task"

#     ai_desc = fields.Text("وصف المهمة", help=SECTION_HELP["desc"], required=True)
#     ai_requirements = fields.Text("المتطلبات", help=SECTION_HELP["reqs"], required=True)
#     ai_attachments_notes = fields.Text("المرفقات (وصف)", help=SECTION_HELP["atts"], required=True)
#     ai_needs_cost = fields.Text("الاحتياجات والتكلفة", help=SECTION_HELP["needs"], required=True)
#     ai_client_info = fields.Text("معلومات العميل (اختياري)", help=SECTION_HELP["client"])

#     # نحافظ على حقل Odoo القياسي description (HTML) ونجمع فيه المخرجات
#     @api.onchange("ai_desc", "ai_requirements", "ai_attachments_notes", "ai_needs_cost", "ai_client_info")
#     def _onchange_ai_sections_fill_description(self):
#         """ننسّق وصف HTML موحد لأغراض التوافق مع باقي ميزات Odoo."""
#         for task in self:
#             parts = []
#             def block(title, body):
#                 if body:
#                     parts.append(f"<h3>{title}</h3><p>{(body or '').replace(chr(10), '<br/>')}</p>")
#             block(_("وصف المهمة"), task.ai_desc)
#             block(_("المتطلبات"), task.ai_requirements)
#             block(_("المرفقات"), task.ai_attachments_notes)
#             block(_("الاحتياجات والتكلفة"), task.ai_needs_cost)
#             if task.ai_client_info:
#                 block(_("معلومات العميل"), task.ai_client_info)
#             task.description = "<div>" + "".join(parts) + "</div>"

#     @api.constrains("ai_desc", "ai_requirements", "ai_attachments_notes", "ai_needs_cost")
#     def _check_required_sections(self):
#         for rec in self:
#             if not (rec.ai_desc and rec.ai_requirements and rec.ai_attachments_notes and rec.ai_needs_cost):
#                 raise ValidationError(_("يجب تعبئة كل الأقسام المطلوبة قبل حفظ المهمة (معلومات العميل اختيارية)."))

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import os

SECTION_HELP = {
    "desc": _("اكتب الهدف ونطاق المهمة."),
    "reqs": _("قائمة بالمتطلبات الفنية والتنظيمية."),
    "atts": _("وصف موجز للمرفقات أو روابطها (الملفات نفسها تُرفق من قسم المرفقات بالأسفل)."),
    "needs": _("الاحتياجات والموارد والتكلفة التقديرية."),
    "client": _("بيانات العميل (اختياري)."),
}

class ProjectTask(models.Model):
    _inherit = "project.task"

    ai_desc = fields.Text("وصف المهمة", help=SECTION_HELP["desc"], required=True)
    ai_requirements = fields.Text("المتطلبات", help=SECTION_HELP["reqs"], required=True)

    # لم تعد إجبارية بناءً على طلبك
    ai_attachments_notes = fields.Text("المرفقات (وصف)", help=SECTION_HELP["atts"], required=False)

    ai_needs_cost = fields.Text("الاحتياجات والتكلفة", help=SECTION_HELP["needs"], required=True)
    ai_client_info = fields.Text("معلومات العميل (اختياري)", help=SECTION_HELP["client"])

    # أسطر المرفقات (+ زر لإضافة عدة ملفات، مع وصف قصير لكل ملف)
    ai_attachment_line_ids = fields.One2many(
        "project.task.ai.attachment", "task_id", string="مرفقات المهمة"
    )

    @api.onchange("ai_desc", "ai_requirements", "ai_attachments_notes", "ai_needs_cost", "ai_client_info")
    def _onchange_ai_sections_fill_description(self):
        """تجميع الحقول في وصف HTML قياسي للتوافق."""
        for task in self:
            parts = []
            def block(title, body):
                if body:
                    parts.append(f"<h3>{title}</h3><p>{(body or '').replace(chr(10), '<br/>')}</p>")
            block(_("وصف المهمة"), task.ai_desc)
            block(_("المتطلبات"), task.ai_requirements)
            if task.ai_attachments_notes:
                block(_("المرفقات"), task.ai_attachments_notes)
            block(_("الاحتياجات والتكلفة"), task.ai_needs_cost)
            if task.ai_client_info:
                block(_("معلومات العميل"), task.ai_client_info)
            task.description = "<div>" + "".join(parts) + "</div>"

    @api.constrains("ai_desc", "ai_requirements", "ai_needs_cost")
    def _check_required_sections(self):
        """الإلزامي الآن: وصف المهمة + المتطلبات + الاحتياجات والتكلفة فقط.
        (المرفقات وصفها اختياري، ومعلومات العميل اختيارية)."""
        for rec in self:
            if not (rec.ai_desc and rec.ai_requirements and rec.ai_needs_cost):
                raise ValidationError(_("يجب تعبئة: وصف المهمة + المتطلبات + الاحتياجات والتكلفة."))

class ProjectTaskAIAttachment(models.Model):
    _name = "project.task.ai.attachment"
    _description = "AI Attachment with Short Description"

    task_id = fields.Many2one("project.task", required=True, ondelete="cascade")
    name = fields.Char("اسم الملف")
    file = fields.Binary("الملف", attachment=True)
    mimetype = fields.Char("نوع الملف")
    short_desc = fields.Char("وصف مختصر (≤ 5 كلمات)")

    def action_ai_suggest_desc(self):
        """اقتراح وصف لا يتجاوز 5 كلمات للمرفق."""
        icp = self.env["ir.config_parameter"].sudo()
        use_mock = (icp.get_param("project_ai_helper.use_mock", "True") == "True")
        key = icp.get_param("project_ai_helper.openai_key") or os.getenv("OPENAI_API_KEY")

        for rec in self:
            hint = rec.name or _("مرفق")
            if use_mock or not key:
                # توليد بسيط لضمان ≤ 5 كلمات
                base = f"{hint} موجز مختصر"
                rec.short_desc = " ".join(base.split()[:5])
                continue

            try:
                from openai import OpenAI
                client = OpenAI(api_key=key)
                prompt = f"لخّص عنوان المرفق «{hint}» في خمس كلمات عربية كحدّ أقصى، بدون علامات ترقيم."
                resp = client.chat.completions.create(
                    model="gpt-4.1-mini",
                    messages=[
                        {"role": "system", "content": "أعد مخرجات قصيرة جدًا (≤ 5 كلمات)."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.3,
                )
                text = resp.choices[0].message.content or ""
                words = text.replace("\n", " ").replace("،", " ").split()
                rec.short_desc = " ".join(words[:5])
            except Exception as e:
                fallback = f"{hint} موجز"
                rec.short_desc = " ".join(fallback.split()[:5])
