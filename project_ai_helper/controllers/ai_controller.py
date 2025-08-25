# import os
# import json
# from odoo import http
# from odoo.http import request

# class ProjectAISuggestions(http.Controller):
#     @http.route("/project_ai/suggest", type="json", auth="user")
#     def suggest(self, section, task_id=None, hint=None):
#         """
#         يرجع قائمة اقتراحات نصية للجزء المطلوب.
#         - إن كان use_mock=True → نعيد اقتراحات محلية.
#         - وإلا نحاول استخدام OpenAI إن توفر API key.
#         """
#         ICP = request.env["ir.config_parameter"].sudo()
#         use_mock = ICP.get_param("project_ai_helper.use_mock", "True") == "True"
#         key = ICP.get_param("project_ai_helper.openai_key") or os.getenv("OPENAI_API_KEY")

#         def mock_suggestions():
#             bank = {
#                 "desc": [
#                     "تلخيص المتطلبات وتحويلها إلى أهداف قابلة للقياس.",
#                     "تحديد نطاق المهمة ومخرجاتها المتوقعة والأطراف المعنية.",
#                     "تجهيز خطة تنفيذ مختصرة مع نقاط تسليم واضحة."
#                 ],
#                 "reqs": [
#                     "صلاحيات الوصول، نموذج البيانات، واجهات الربط، بيئة اختبار.",
#                     "اعتماد المتطلبات من الإدارة، تحديد المسؤوليات، خطة زمنية.",
#                     "تعريف KPIs، توثيق المعايير الفنية، قوالب التسليم."
#                 ],
#                 "atts": [
#                     "مرفق: ملف المتطلبات بصيغة PDF + روابط API.",
#                     "مرفق: تصميمات Figma + لقطات شاشة توضيحية.",
#                     "مرفق: مستند مخطط سير العمل + جداول بيانات مساندة."
#                 ],
#                 "needs": [
#                     "مورد: مطوّر + محلل نظم. تكلفة تقديرية 6,000 ريال.",
#                     "خادم اختباري + اشتراك API خارجي. تكلفة 1,500 ريال.",
#                     "8 أيام عمل، مراجعتين، مخاطر متوسطة، هامش احتياطي 15%."
#                 ],
#                 "client": [
#                     "الاسم، الجهة، البريد، الهاتف، مدير التواصل."
#                 ],
#             }
#             base = bank.get(section, [])
#             # لو فيه hint نضيف اقتراح إضافي مبني عليه
#             if hint:
#                 base = [f"اقتراح بناءً على تلميحك «{hint}»: ..."] + base
#             return base[:10]

#         suggestions = []
#         if use_mock or not key:
#             suggestions = mock_suggestions()
#         else:
#             # محاولة استخدام OpenAI (اختياري)
#             try:
#                 from openai import OpenAI
#                 client = OpenAI(api_key=key)
#                 prompt = f"أعطِ 5 اقتراحات قصيرة لقسم '{section}' داخل وصف مهمة مشروع. التلميح: {hint or 'بدون'}."
#                 resp = client.chat.completions.create(
#                     model="gpt-4o-mini",
#                     messages=[{"role":"system","content":"انت خبير إدارة مشاريع. أعد إجابات نقطية مختصرة."},
#                               {"role":"user","content": prompt}],
#                     temperature=0.4,
#                     n=1,
#                 )
#                 text = resp.choices[0].message.content
#                 # نفصل النقاط لاقتراحات
#                 suggestions = [s.strip("-• ").strip() for s in text.split("\n") if s.strip()]
#             except Exception as e:
#                 suggestions = mock_suggestions() + [f"(تنبيه) استخدمنا وضع تجريبي: {e}"]

#         # أسئلة جاهزة (3-10) لكل قسم - تُعرض كأزرار
#         questions = {
#             "desc": ["ما الهدف الرئيسي؟", "ما نطاق العمل؟", "ما المخرجات المتوقعة؟"],
#             "reqs": ["ما المتطلبات الفنية؟", "ما الموارد البشرية؟", "ما القيود/المخاطر؟"],
#             "atts": ["ما الملفات المتوفرة؟", "هل توجد روابط خارجية؟", "مستندات التصميم؟"],
#             "needs": ["كم التكلفة؟", "ما مدة التنفيذ؟", "ما خطة المراجعات؟"],
#             "client": ["من جهة العميل؟", "طريقة التواصل؟", "صلاحيات الوصول؟"],
#         }
#         return {"suggestions": suggestions[:10], "questions": questions.get(section, [])}



import os
from odoo import http, _
from odoo.http import request

class ProjectAISuggestions(http.Controller):
    @http.route("/project_ai/suggest", type="json", auth="user")
    def suggest(self, section, task_id=None, hint=None):
        """يرجع اقتراحات وأسئلة حسب القسم.
        section: desc | reqs | atts | needs | client | att_desc
        - att_desc: اقتراحات قصيرة (≤ 5 كلمات) لوصف ملف مرفق.
        """
        ICP = request.env["ir.config_parameter"].sudo()
        use_mock = ICP.get_param("project_ai_helper.use_mock", "True") == "True"
        key = ICP.get_param("project_ai_helper.openai_key") or os.getenv("OPENAI_API_KEY")

        def mock_bank(sec):
            data = {
                "desc": [
                    "تلخيص الهدف والمخرجات المتوقعة.",
                    "تحديد نطاق العمل والأطراف المعنية.",
                    "خطة تنفيذ مختصرة بنقاط تسليم."
                ],
                "reqs": [
                    "صلاحيات الوصول وبيئة اختبار.",
                    "تعريف KPIs وخطة زمنية.",
                    "توثيق المعايير الفنية."
                ],
                "atts": [
                    "PDF المتطلبات + روابط API.",
                    "تصميمات Figma ولقطات.",
                    "مخطط سير العمل + جداول."
                ],
                "needs": [
                    "مطور + محلل، 8 أيام عمل.",
                    "خادم اختباري + اشتراك API.",
                    "مراجعتان وهامش 15%."
                ],
                "client": [
                    "اسم العميل، الجهة، التواصل.",
                ],
                "att_desc": [
                    "ملف متطلبات المشروع",
                    "تصميمات واجهات أولية",
                    "مخطط سير العمل",
                ],
            }
            base = data.get(sec, [])
            if hint:
                base = [f"بناءً على «{hint}»"] + base
            # att_desc يجب أن تكون ≤ 5 كلمات
            if sec == "att_desc":
                trimmed = []
                for s in base:
                    trimmed.append(" ".join(s.split()[:5]))
                return trimmed[:10]
            return base[:10]

        if use_mock or not key:
            suggestions = mock_bank(section)
        else:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=key)
                if section == "att_desc":
                    prompt = f"أعطِ 5 اقتراحات قصيرة جدًا (≤ 5 كلمات) لوصف مرفق بعنوان: {hint or 'غير محدد'}."
                else:
                    prompt = f"أعطِ 5 اقتراحات قصيرة لقسم '{section}'. التلميح: {hint or 'بدون'}."
                resp = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role":"system","content":"أجب بالعربية بنقاط قصيرة."},
                              {"role":"user","content": prompt}],
                    temperature=0.4,
                )
                text = resp.choices[0].message.content or ""
                lines = [l.strip("-• ").strip() for l in text.split("\n") if l.strip()]
                if section == "att_desc":
                    lines = [" ".join(l.split()[:5]) for l in lines]
                suggestions = lines[:10]
            except Exception:
                suggestions = mock_bank(section)

        questions = {
            "desc": ["ما الهدف الرئيسي؟", "ما نطاق العمل؟", "ما المخرجات؟"],
            "reqs": ["المتطلبات الفنية؟", "الموارد البشرية؟", "القيود/المخاطر؟"],
            "atts": ["ما الملفات؟", "روابط خارجية؟", "مستندات تصميم؟"],
            "needs": ["التكلفة؟", "المدة؟", "نقاط المراجعة؟"],
            "client": ["اسم العميل؟", "التواصل؟", "الصلاحيات؟"],
            "att_desc": ["ما هو نوع الملف؟", "ما الغرض؟", "من المستفيد؟"],
        }
        return {"suggestions": suggestions, "questions": questions.get(section, [])}

