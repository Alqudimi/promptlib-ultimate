# توثيق الواجهة البرمجية (API Documentation) 📄

توفر مكتبة `PromptLib Ultimate` واجهة برمجية (API) قوية ومرنة للتفاعل مع المطالبات (Prompts) برمجياً.

## 1. الفئة الأساسية (The Main Class)

### `PromptLib`
الفئة الرئيسية التي تدير جميع العمليات في المكتبة.

#### **التهيئة (Initialization)**
```python
from promptlib.core.api import PromptLib

# تهيئة المكتبة (تنشئ قاعدة بيانات افتراضية باسم promptlib.db)
lib = PromptLib(db_path="my_prompts.db")
```

---

## 2. العمليات الأساسية (Core Operations)

### `create_prompt(name: str, content: str, **kwargs) -> Prompt`
إنشاء مطالبة جديدة وحفظها في قاعدة البيانات وفهرستها للبحث.

*   **المدخلات:**
    *   `name`: اسم المطالبة (فريد).
    *   `content`: نص المطالبة (يدعم المتغيرات مثل `{name}`).
    *   `**kwargs`: وسائط إضافية (مثل `description`, `tags`, `category`).
*   **المخرجات:** كائن من نوع `Prompt`.

---

### `get_prompt(prompt_id: UUID) -> Optional[Prompt]`
استرجاع مطالبة معينة باستخدام معرفها الفريد (UUID).

---

### `delete_prompt(prompt_id: UUID) -> None`
حذف مطالبة من قاعدة البيانات وفهرس البحث.

---

### `render(prompt_id: UUID, variables: Optional[Dict[str, Any]] = None) -> str`
تنفيذ المطالبة واستبدال المتغيرات بالقيم الفعلية.

*   **المدخلات:**
    *   `prompt_id`: معرف المطالبة.
    *   `variables`: قاموس يحتوي على قيم المتغيرات.
*   **المخرجات:** النص النهائي للمطالبة بعد المعالجة.

---

## 3. محرك البحث (Search Engine)

### `search(query: str, k: int = 5, semantic_weight: float = 0.7) -> List[Prompt]`
البحث الهجين (نصي + دلالي) عن المطالبات.

*   **المدخلات:**
    *   `query`: نص البحث.
    *   `k`: عدد النتائج المطلوبة.
    *   `semantic_weight`: وزن البحث الدلالي (من 0 إلى 1).

---

### `semantic_search(query: str, k: int = 5) -> List[Prompt]`
البحث الدلالي الصرف (Semantic Search) بناءً على المعنى وليس فقط الكلمات.

---

## 4. التحسين والأتمتة (Optimization & Automation)

### `optimize_prompt(prompt_id: UUID) -> Dict[str, Any]`
تحليل المطالبة واقتراح تحسينات لزيادة دقتها وفعاليتها مع النماذج اللغوية.

---

### `run_agent(agent_id: UUID, task: str, data: Dict[str, Any]) -> Dict[str, Any]`
تشغيل وكيل (Agent) معين لتنفيذ مهمة محددة بناءً على البيانات المقدمة.

---

## 5. نماذج البيانات (Data Models)

### `Prompt`
كائن يمثل المطالبة، ويحتوي على الحقول التالية:
*   `id`: UUID
*   `name`: str
*   `content`: str
*   `tags`: List[str]
*   `created_at`: datetime
*   `usage_count`: int

---

## معالجة الأخطاء (Error Handling) ⚠️

تستخدم المكتبة استثناءات بايثون القياسية:
*   `ValueError`: عند عدم العثور على مطالبة أو إرسال مدخلات خاطئة.
*   `sqlite3.Error`: في حالة وجود مشاكل في قاعدة البيانات.

---

**ملاحظة:** تأكد دائماً من تهيئة المكتبة قبل البدء بأي عمليات.
