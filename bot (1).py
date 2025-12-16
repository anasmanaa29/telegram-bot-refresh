#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import asyncio

# إعداد السجل
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# توكن التليجرام
TOKEN = "8500981606:AAHK0BI-4wS_fvfwBFUtCOg7CdWbvqrZdes"

# المواقع المستهدفة
WEBSITES = {
    "refreshsims": {
        "url": "https://refreshsims.net/",
        "phone_input_selector": "input[type='text']",
        "submit_button_selector": "button",
        "result_selector": ".result, .message, [class*='result'], [class*='message'], .alert"
    },
    "aloha": {
        "url": "https://refresh.telecom.co.il/home",
        "phone_input_selector": "input[type='text']",
        "submit_button_selector": "button",
        "result_selector": ".result, .message, [class*='result'], [class*='message'], .alert"
    },
    "layan": {
        "url": "https://rn.layan-t.net/",
        "phone_input_selector": "input[type='text']",
        "submit_button_selector": "button",
        "result_selector": ".result, .message, [class*='result'], [class*='message'], .alert, [role='alert']"
    }
}

def init_driver():
    """تهيئة متصفح Selenium"""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        return driver
    except Exception as e:
        logger.error(f"خطأ في تهيئة المتصفح: {e}")
        return None

def check_refresh_sims(phone_number):
    """فحص رقم الهاتف على موقع refreshsims.net"""
    try:
        driver = init_driver()
        if not driver:
            return "❌ خطأ في تهيئة المتصفح"
        
        driver.get(WEBSITES["refreshsims"]["url"])
        time.sleep(3)
        
        # البحث عن حقل الإدخال (input[type='tel'])
        phone_input = driver.find_element(By.CSS_SELECTOR, "input[type='tel']")
        phone_input.clear()
        phone_input.send_keys(phone_number)
        time.sleep(1)
        
        # البحث عن زر التحديث والضغط عليه
        buttons = driver.find_elements(By.TAG_NAME, "button")
        for button in buttons:
            if "تحديث" in button.text or "refresh" in button.text.lower():
                button.click()
                break
        
        time.sleep(3)
        
        # محاولة استخراج النتيجة من الرسالة في الأعلى
        try:
            # البحث عن رسالة النتيجة (تظهر في الأعلى عادة)
            result_elements = driver.find_elements(By.CSS_SELECTOR, "[role='alert'], .alert, [class*='message'], [class*='result'], [class*='notification']")
            if result_elements:
                result_text = result_elements[0].text.strip()
                if result_text:
                    return f"✅ refreshsims.net:\n{result_text}"
        except:
            pass
        
        # محاولة أخرى للبحث عن أي نص مرئي
        try:
            page_text = driver.find_element(By.TAG_NAME, "body").text
            # استخراج أول 300 حرف من النص
            return f"✅ refreshsims.net:\n{page_text[:300]}"
        except:
            return "✅ refreshsims.net: تم إرسال الطلب"
        
    except Exception as e:
        logger.error(f"خطأ في refreshsims: {e}")
        return f"❌ خطأ في refreshsims.net: {str(e)}"
    finally:
        try:
            driver.quit()
        except:
            pass

def check_aloha(phone_number):
    """فحص رقم الهاتف على موقع refresh.telecom.co.il"""
    try:
        driver = init_driver()
        if not driver:
            return "❌ خطأ في تهيئة المتصفح"
        
        driver.get(WEBSITES["aloha"]["url"])
        time.sleep(3)
        
        # البحث عن حقل الإدخال
        phone_input = driver.find_element(By.CSS_SELECTOR, "input[type='text']")
        phone_input.clear()
        phone_input.send_keys(phone_number)
        time.sleep(1)
        
        # البحث عن زر التحديث والضغط عليه
        buttons = driver.find_elements(By.TAG_NAME, "button")
        for button in buttons:
            if "تحديث" in button.text or "refresh" in button.text.lower():
                button.click()
                break
        
        time.sleep(3)
        
        # محاولة استخراج النتيجة
        try:
            result_elements = driver.find_elements(By.CSS_SELECTOR, ".alert, [class*='message'], [class*='result'], [role='alert']")
            if result_elements:
                result_text = result_elements[0].text
                if result_text:
                    return f"✅ ALOHA (Telecom):\n{result_text}"
        except:
            pass
        
        # محاولة أخرى
        page_text = driver.find_element(By.TAG_NAME, "body").text
        return f"✅ ALOHA (Telecom):\n{page_text[:200]}"
        
    except Exception as e:
        logger.error(f"خطأ في ALOHA: {e}")
        return f"❌ خطأ في ALOHA: {str(e)}"
    finally:
        try:
            driver.quit()
        except:
            pass

def check_layan(phone_number):
    """فحص رقم الهاتف على موقع rn.layan-t.net"""
    try:
        driver = init_driver()
        if not driver:
            return "❌ خطأ في تهيئة المتصفح"
        
        driver.get(WEBSITES["layan"]["url"])
        time.sleep(3)
        
        # البحث عن حقل الإدخال
        phone_input = driver.find_element(By.CSS_SELECTOR, "input[type='text']")
        phone_input.clear()
        phone_input.send_keys(phone_number)
        time.sleep(1)
        
        # البحث عن زر التحديث والضغط عليه
        buttons = driver.find_elements(By.TAG_NAME, "button")
        for button in buttons:
            if "تحديث" in button.text or "refresh" in button.text.lower():
                button.click()
                break
        
        time.sleep(3)
        
        # محاولة استخراج النتيجة
        try:
            result_elements = driver.find_elements(By.CSS_SELECTOR, ".alert, [class*='message'], [class*='result'], [role='alert']")
            if result_elements:
                result_text = result_elements[0].text
                if result_text:
                    return f"✅ Layan Telecom:\n{result_text}"
        except:
            pass
        
        # محاولة أخرى
        page_text = driver.find_element(By.TAG_NAME, "body").text
        return f"✅ Layan Telecom:\n{page_text[:200]}"
        
    except Exception as e:
        logger.error(f"خطأ في Layan: {e}")
        return f"❌ خطأ في Layan: {str(e)}"
    finally:
        try:
            driver.quit()
        except:
            pass

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /start"""
    await update.message.reply_text(
        "مرحباً! 👋\n\n"
        "أنا بوت تحديث الأرقام. أرسل لي رقم هاتفك وسأتحقق من حالته على ثلاثة مواقع:\n"
        "1. 🌐 refreshsims.net\n"
        "2. 🌐 refresh.telecom.co.il (ALOHA)\n"
        "3. 🌐 rn.layan-t.net (Layan)\n\n"
        "أرسل الرقم الآن (مثال: 0535822755)"
    )

async def handle_phone_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج رسائل رقم الهاتف"""
    phone_number = update.message.text.strip()
    
    # التحقق من صيغة الرقم
    if not phone_number.isdigit() or len(phone_number) < 9:
        await update.message.reply_text("❌ يرجى إدخال رقم هاتف صحيح (مثال: 0535822755)")
        return
    
    # إرسال رسالة الانتظار
    wait_msg = await update.message.reply_text("⏳ جاري الفحص على المواقع الثلاثة... يرجى الانتظار...")
    
    try:
        # فحص المواقع الثلاثة بشكل متوازي
        results = await asyncio.gather(
            asyncio.to_thread(check_refresh_sims, phone_number),
            asyncio.to_thread(check_aloha, phone_number),
            asyncio.to_thread(check_layan, phone_number)
        )
        
        # تجميع النتائج
        response = f"📱 نتائج الفحص للرقم: {phone_number}\n\n"
        response += "=" * 40 + "\n\n"
        for result in results:
            response += result + "\n\n"
        
        # حذف رسالة الانتظار وإرسال النتائج
        await wait_msg.delete()
        await update.message.reply_text(response)
        
    except Exception as e:
        logger.error(f"خطأ في معالجة الطلب: {e}")
        await wait_msg.delete()
        await update.message.reply_text(f"❌ حدث خطأ: {str(e)}")

async def main() -> None:
    """بدء البوت"""
    # إنشاء التطبيق
    application = Application.builder().token(TOKEN).build()
    
    # إضافة المعالجات
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_phone_number))
    
    # بدء البوت
    logger.info("🤖 البوت قيد التشغيل...")
    await application.run_polling()

if __name__ == '__main__':
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_phone_number))
    logger.info("🤖 البوت قيد التشغيل...")
    application.run_polling()
