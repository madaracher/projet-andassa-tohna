// Project andassa tohna - English (LTR) / Hebrew (RTL) texts
// Load after js/auth.js. Elements with data-i18n="key" get the text of the current language.
const TEXTS = {
  en: {
    navHome: "Home",
    navLogin: "Log in",
    navRegister: "Register",
    navLogout: "Log out",
    navHello: "Hello,",
    registerPageTitle: "Create an account - Andassa Tohna",
    registerTitle: "Create an account",
    fullName: "Full name",
    email: "Email",
    password: "Password",
    confirmPassword: "Confirm password",
    passwordRule: PASSWORD_RULE,
    acceptBefore: "I accept the",
    terms: "Terms of Service",
    acceptAnd: "and the",
    privacy: "Privacy Policy",
    registerButton: "Create account",
    registerLoading: "Creating account...",
    haveAccount: "Already have an account?",
    errorName: "Full name must contain at least 2 characters.",
    errorEmail: "Please enter a valid email address.",
    errorMismatch: "The two passwords do not match.",
    errorTerms: "You must accept the Terms of Service and the Privacy Policy.",
    errorDuplicate: "An account with this email already exists. Try logging in instead.",
    errorNetwork: "Cannot reach the server. Is the backend running?",
    errorTooMany: "Too many attempts. Please wait a few minutes and try again.",
    errorService: "Authentication service error. Try again later.",
    success: "Account created. You can now log in.",
    successConfirm: "Account created. Check your inbox to confirm your email address.",
    redirecting: "Redirecting to the login page...",
    termsPageTitle: "Terms of Service - Andassa Tohna",
    terms1: "Andassa Tohna is a student project. It is provided for learning and testing.",
    terms2: "Give correct information when you create your account, and keep your password secret.",
    terms3: "Do not publish illegal, misleading or offensive content.",
    privacyPageTitle: "Privacy Policy - Andassa Tohna",
    privacy1: "We store your full name, your email address and the dates of your logins, logouts and password changes.",
    privacy2: "This information is used only to manage your account and keep it secure.",
    privacy3: "Accounts and data are stored with Supabase. Your password is never stored in readable form.",
  },
  he: {
    navHome: "דף הבית",
    navLogin: "התחברות",
    navRegister: "הרשמה",
    navLogout: "התנתקות",
    navHello: "שלום,",
    registerPageTitle: "יצירת חשבון - Andassa Tohna",
    registerTitle: "יצירת חשבון",
    fullName: "שם מלא",
    email: "דואר אלקטרוני",
    password: "סיסמה",
    confirmPassword: "אימות סיסמה",
    passwordRule: "לפחות 8 תווים, כולל אות גדולה אחת באנגלית וספרה אחת.",
    acceptBefore: "אני מאשר/ת את",
    terms: "תנאי השימוש",
    acceptAnd: "ואת",
    privacy: "מדיניות הפרטיות",
    registerButton: "יצירת חשבון",
    registerLoading: "החשבון נוצר...",
    haveAccount: "כבר יש לך חשבון?",
    errorName: "השם המלא חייב להכיל לפחות 2 תווים.",
    errorEmail: "יש להזין כתובת דואר אלקטרוני תקינה.",
    errorMismatch: "הסיסמאות אינן זהות.",
    errorTerms: "יש לאשר את תנאי השימוש ואת מדיניות הפרטיות.",
    errorDuplicate: "כבר קיים חשבון עם כתובת הדואר האלקטרוני הזו. אפשר לנסות להתחבר.",
    errorNetwork: "לא ניתן להתחבר לשרת. האם השרת פועל?",
    errorTooMany: "יותר מדי ניסיונות. יש להמתין מספר דקות ולנסות שוב.",
    errorService: "שגיאה בשירות ההתחברות. יש לנסות שוב מאוחר יותר.",
    success: "החשבון נוצר. אפשר להתחבר עכשיו.",
    successConfirm: "החשבון נוצר. יש לאשר את הכתובת דרך ההודעה שנשלחה לדואר האלקטרוני שלך.",
    redirecting: "מעבר לדף ההתחברות...",
    termsPageTitle: "תנאי השימוש - Andassa Tohna",
    terms1: "Andassa Tohna הוא פרויקט סטודנטים, המיועד ללמידה ולבדיקות.",
    terms2: "יש למסור פרטים נכונים בעת יצירת החשבון ולשמור על סודיות הסיסמה.",
    terms3: "אין לפרסם תוכן לא חוקי, מטעה או פוגעני.",
    privacyPageTitle: "מדיניות הפרטיות - Andassa Tohna",
    privacy1: "אנו שומרים את השם המלא, כתובת הדואר האלקטרוני ומועדי ההתחברות, ההתנתקות ושינוי הסיסמה.",
    privacy2: "המידע משמש רק לניהול החשבון ולאבטחתו.",
    privacy3: "החשבונות והנתונים נשמרים ב-Supabase. הסיסמה לעולם אינה נשמרת בצורה קריאה.",
  },
};

function currentLanguage() {
  return document.documentElement.dir === "rtl" ? "he" : "en";
}

function t(key) {
  return TEXTS[currentLanguage()][key];
}

function applyTranslations() {
  document.documentElement.lang = currentLanguage();
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    element.textContent = t(element.dataset.i18n);
  });
}

applyTranslations();
document.addEventListener("directionchange", applyTranslations);
