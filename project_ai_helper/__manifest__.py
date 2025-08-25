# {
#     "name": "Project AI Helper",
#     "summary": "قسم وصف المهمة الذكي: عناوين ثابتة + اقتراحات بالذكاء الاصطناعي",
#     "version": "17.0.1.0.0",
#     "author": "Essa (POC)",
#     "website": "https://example.local",
#     "category": "Project",
#     "license": "LGPL-3",
#     "depends": ["project", "web"],
#     "data": [
#         "views/project_task_views.xml",
#         "views/res_config_settings_views.xml",
#     ],
#     "assets": {
#         "web.assets_backend": [
#             "project_ai_helper/static/src/js/ai_widget.js",
#             "project_ai_helper/static/src/xml/ai_widget.xml",
#             "project_ai_helper/static/src/css/ai_widget.css",
#         ]
#     },
#     "installable": True,
#     "application": False,
# }

# {
#     "name": "Project AI Helper",
#     "summary": "قسم وصف المهمة الذكي: عناوين ثابتة + اقتراحات بالذكاء الاصطناعي + مرفقات متعددة بوصف قصير",
#     "version": "17.0.1.1.0",
#     "author": "Essa (POC)",
#     "website": "https://example.local",
#     "category": "Project",
#     "license": "LGPL-3",
#     "depends": ["project", "web"],
#     "data": [
#         "views/project_task_views1.xml",
#         "views/res_config_settings_views.xml",
#     ],
#     "assets": {
#         "web.assets_backend": [
#             "project_ai_helper/static/src/js/ai_widget.js",
#             "project_ai_helper/static/src/xml/ai_widget.xml",
#             "project_ai_helper/static/src/css/ai_widget.css",
#         ]
#     },
#     "installable": True,
#     "application": False,
# }


{
    "name": "Project AI Helper",
    "summary": "قسم وصف المهمة الذكي: عناوين ثابتة + اقتراحات بالذكاء الاصطناعي + مرفقات متعددة بوصف قصير",
    "version": "17.0.1.1.0",
    "author": "Essa (POC)",
    "website": "https://example.local",
    "category": "Project",
    "license": "LGPL-3",
    "depends": ["project", "web"],
    "data": [
        "views/project_task_views1.xml",   # ✅ هنا صححت الاسم
        "views/res_config_settings_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "project_ai_helper/static/src/js/ai_widget.js",
            "project_ai_helper/static/src/xml/ai_widget.xml",
            "project_ai_helper/static/src/css/ai_widget.css",
        ]
    },
    "installable": True,
    "application": False, 
}
