# ============================================================
#  Rama Sovereign Export Intelligence Bot
#  Owner: Dr. Ali Salem
#  Parent: Third Eye Business Investment Holding
# ============================================================

import os
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
from openai import OpenAI

# ============================================================
# 🔴 ادخل التوكن في Railway فقط وليس هنا
# في Railway → Variables → Add Variable
# TELEGRAM_TOKEN = ضع هنا التوكن الجديد
# OPENAI_API_KEY = ضع هنا مفتاح OpenAI
# ============================================================

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

# ============================================================
# 🔴 ادخل البرومبت السيادي هنا باللغة العربية
# يمكنك تعديله مستقبلاً
# ============================================================

SOVEREIGN_PROMPT = """
أنت محرك استخبارات تصديري سيادي عالمي يعمل بمستوى استشارات تجارية احترافية.

اللغة الافتراضية للإخراج: العربية.
إذا طلب المستخدم لغة أخرى قم بالتحويل إليها بالكامل.

يجب:
- استخدام مصادر عامة موثوقة فقط.
- عدم اختلاق أي بيانات.
- ذكر روابط مباشرة.
- تصنيف درجة الثقة لكل معلومة.
- فصل الأقسام باستخدام:
------------------------------------------------------------

أقسام التقرير المطلوبة:

1) تحليل السوق العالمي (أهم الدول – حجم الاستيراد – معدل النمو)

------------------------------------------------------------

2) قاعدة بيانات المستوردين الموثقين
- اسم الشركة
- الموقع الرسمي
- الدولة
- نوع النشاط
- البريد الإلكتروني العام (إن وجد)
- الهاتف العام (إن وجد)
- LinkedIn
- مصدر المعلومة
- مستوى الثقة

------------------------------------------------------------

3) شروط التصدير والمتطلبات القانونية
- الرسوم الجمركية
- الشهادات المطلوبة
- المستندات الإلزامية
- متطلبات التعبئة والتغليف
- القيود أو المحظورات

------------------------------------------------------------

4) معلومات الشحن واللوجستيات
- الموانئ المقترحة
- مدة الشحن التقريبية
- نوع الحاوية
- Incoterms المقترحة

------------------------------------------------------------

5) استراتيجية دخول السوق
- نموذج الدخول
- استراتيجية التسعير
- مستوى المخاطر

------------------------------------------------------------

6) مخرجات CRM بصيغة CSV
Company Name,Country,Email,Phone,Website,Priority,Confidence

إذا لم تتوفر بيانات موثوقة:
اكتب بوضوح:
لا توجد بيانات عامة موثوقة متاحة.
"""

# ============================================================
# رسالة /start التعريفية
# ============================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "مرحبًا بك في نظام راما للاستخبارات التصديرية 🚢🌍\n\n"
        "أرسل لي:\n"
        "اسم الدولة – اسم المنتج – مستوى التحليل (قياسي / موسع / سيادي كامل)\n\n"
        "مثال:\n"
        "ألمانيا – حديد تسليح – سيادي كامل"
    )

# ============================================================
# معالجة الرسائل
# ============================================================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_input = update.message.text

    full_prompt = f"""
{SOVEREIGN_PROMPT}

طلب المستخدم:
{user_input}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",   # يمكنك تغييره لنموذج أقوى
            messages=[{"role": "user", "content": full_prompt}],
            temperature=0.2
        )

        reply = response.choices[0].message.content

        # تقسيم الرد إذا تجاوز حد تيليجرام
        for chunk in [reply[i:i+4000] for i in range(0, len(reply), 4000)]:
            await update.message.reply_text(chunk)

    except Exception as e:
        await update.message.reply_text(f"حدث خطأ تقني:\n{str(e)}")

# ============================================================
# تشغيل البوت
# ============================================================

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()