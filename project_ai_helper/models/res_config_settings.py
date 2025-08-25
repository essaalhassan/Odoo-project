from odoo import api, fields, models

class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    project_ai_openai_key = fields.Char("OpenAI API Key", config_parameter="project_ai_helper.openai_key")
    project_ai_use_mock = fields.Boolean("استخدام اقتراحات تجريبية (بدون اتصال خارجي)",
                                         config_parameter="project_ai_helper.use_mock",
                                         default=True)
