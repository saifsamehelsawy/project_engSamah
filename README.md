# Blog Project

تطبيق ويب بسيط لعرض وإدارة التدوينات (Blog) باستخدام Flask مع دعم الإضافات (Plugins).

## الهيكل العام

```
blog_project/
│
├── app/
│   ├── __init__.py              ← يحتوي على create_app()
│   ├── routes.py                ← يحتوي على الراوترات (عرض، إضافة، حذف تدوينة)
│   ├── models.py                ← تعريف Post model وقاعدة البيانات
│   ├── plugins/
│   │   ├── __init__.py
│   │   ├── plugin_interface.py  ← تعريف واجهة الإضافات
│   │   └── example_plugin.py    ← مثال لإضافة (Plugin)
│   └── templates/               ← مجلد القوالب (HTML)
│       ├── index.html           ← لعرض التدوينات
│       └── add_post.html        ← لإضافة تدوينة
│
├── instance/
│   └── blog.db                  ← قاعدة البيانات (Flask ينشئها هنا)
│
├── config.py                    ← إعدادات التطبيق (database URI وغيره)
├── run.py                       ← الملف الرئيسي لتشغيل التطبيق
├── requirements.txt             ← المكتبات المطلوبة
└── README.md                    ← وصف المشروع
```

## الاستخدام

1. إنشاء البيئة الافتراضية وتثبيت المتطلبات:
   ```bash
   python -m venv venv
   source venv/bin/activate  # أو venv\Scripts\activate على ويندوز
   pip install -r requirements.txt
   ```

2. تشغيل التطبيق:
   ```bash
   python run.py
   ```

3. التطبيق سيكون متاحًا على: http://localhost:5000

## المميزات
- عرض جميع التدوينات
- إضافة تدوينة جديدة
- نظام إضافات (Plugins) مرن
- استخدام Bootstrap للتصميم
- قاعدة بيانات SQLite 