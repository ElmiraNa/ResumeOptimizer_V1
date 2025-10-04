import instructor
from openai import OpenAI
from pydantic import BaseModel, Field
from typing import List, Optional

# --- 1. تنظیمات OpenRouter ---
OPENROUTER_API_KEY = "YOUR_OPENROUTER_API_KEY"  
YOUR_APP_NAME = "ResumeOptimizer"

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

# ایجاد کلاینت Instructor
instructor_client = instructor.from_openai(client)

# --- 2. مدل Pydantic برای رزومه ---
class Resume(BaseModel):
    name: Optional[str] = Field(None, description="نام کامل فرد")
    email: Optional[str] = Field(None, description="ایمیل")
    phone: Optional[str] = Field(None, description="شماره تماس")
    skills: List[str] = Field(default_factory=list, description="مهارت‌های فنی و نرم")
    experiences: List[str] = Field(default_factory=list, description="خلاصه‌ی موقعیت‌های شغلی قبلی")
    education: List[str] = Field(default_factory=list, description="تحصیلات")
    certifications: List[str] = Field(default_factory=list, description="گواهی‌نامه‌ها")
    summary: Optional[str] = Field(None, description="خلاصه حرفه‌ای")

# --- 3. مدل خروجی: پیشنهادات بهینه‌سازی ---
class OptimizationSuggestions(BaseModel):
    suggestions: List[str] = Field(
        description="لیستی از پیشنهادات دقیق برای به‌روزرسانی رزومه بر اساس آگهی شغلی. هر پیشنهاد باید عملی و مشخص باشد."
    )

# --- 4. تابع اصلی ---
def optimize_resume(resume_text: str, job_description: str) -> List[str]:
    # مرحله 1: استخراج ساختاریافته از رزومه
    try:
        structured_resume: Resume = instructor_client.chat.completions.create(
            model="openai/gpt-4-turbo",  # یا هر مدل دیگری از OpenRouter
            response_model=Resume,
            messages=[
                {"role": "user", "content": f"رزومه زیر را تحلیل کن و اطلاعات ساختاریافته آن را استخراج کن:\n\n{resume_text}"}
            ]
        )
    except Exception as e:
        raise Exception(f"خطا در استخراج رزومه: {e}")

    # مرحله 2: ارسال به مدل برای پیشنهاد تغییرات
    prompt = f"""
    شما یک مشاور حرفه‌ای شغلی هستید. 
    وظیفه شما این است که رزومه یک فرد را بر اساس یک آگهی شغلی خاص بهینه کنید.

    **آگهی شغلی:**
    {job_description}

    **رزومه فعلی (ساختاریافته):**
    - مهارت‌ها: {', '.join(structured_resume.skills) if structured_resume.skills else 'ندارد'}
    - تجربه‌ها: {' | '.join(structured_resume.experiences) if structured_resume.experiences else 'ندارد'}
    - تحصیلات: {' | '.join(structured_resume.education) if structured_resume.education else 'ندارد'}
    - گواهی‌نامه‌ها: {', '.join(structured_resume.certifications) if structured_resume.certifications else 'ندارد'}
    - خلاصه: {structured_resume.summary or 'ندارد'}

    لطفاً لیستی از پیشنهادات **عملی و مشخص** ارائه دهید که فرد بتواند رزومه‌اش را برای این موقعیت شغلی بهینه کند.
    هر پیشنهاد باید یکی از موارد زیر باشد:
    - تأکید بیشتر روی یک مهارت خاص
    - بازنویسی یک تجربه شغلی برای نشان دادن تطابق بیشتر
    - پیشنهاد اضافه کردن یک کلمه کلیدی از آگهی شغلی
    - پیشنهاد حذف یا کاهش جزئیات غیرمرتبط

    فقط پیشنهادات را به صورت لیستی از جملات کوتاه و مستقیم برگردان.
    """

    try:
        suggestions: OptimizationSuggestions = instructor_client.chat.completions.create(
            model="anthropic/claude-3.5-sonnet",  # یا "openai/gpt-4o" — مدل‌های قوی OpenRouter
            response_model=OptimizationSuggestions,
            messages=[{"role": "user", "content": prompt}]
        )
        return suggestions.suggestions
    except Exception as e:
        raise Exception(f"خطا در تولید پیشنهادات: {e}")

# --- 5. مثال استفاده ---
if __name__ == "__main__":
    resume = """
    علی رضایی
    alirezaei@email.com | 09123456789
    مهندس نرم‌افزار با ۳ سال تجربه در توسعه وب.
    مهارت‌ها: Python, JavaScript, React, Docker, SQL
    تجربه:
    - توسعه‌دهنده فول‌استک در شرکت فناوری آینده (۱۴۰۰-۱۴۰۲)
    - کارآموز در شرکت داده‌پرداز (۱۳۹۹)
    تحصیلات: کارشناسی مهندسی کامپیوتر، دانشگاه تهران
    گواهی‌نامه: AWS Certified Developer
    خلاصه: علاقه‌مند به یادگیری فناوری‌های جدید و حل مسئله
    """

    job_desc = """
    شرکت ما به دنبال یک مهندس نرم‌افزار Senior برای تیم DevOps است.
    مهارت‌های مورد نیاز: Python, Docker, Kubernetes, CI/CD, AWS.
    تجربه در مدیریت زیرساخت‌های ابری الزامی است.
    آشنایی با Terraform یک مزیت محسوب می‌شود.
    """

    suggestions = optimize_resume(resume, job_desc)
    print("✅ پیشنهادات برای بهینه‌سازی رزومه:\n")
    for i, s in enumerate(suggestions, 1):
        print(f"{i}. {s}")