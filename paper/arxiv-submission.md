# رفع الورقة على arXiv: الخطوات وكل خانة بقيمتها

الرفع لازم يتعمل من حسابك على arXiv (`mostafalotfy@mehnalabs.com`). مفيش حد غيرك يقدر يعمله، لأنه بيحتاج تسجيل دخول.

## قبل ما تبدأ

- نزّل الملف `paper/anas-bench-arxiv.tar.gz` من الـ branch على جهازك. ده الملف اللي هترفعه، وتقدر تنزّله من صفحة الريبو على GitHub.
- افتح `paper/main.pdf` واقرأه. الورقة فيها جملة بتقول إن المؤلف راجع الشغل، فلازم القراية دي تحصل قبل النشر.

## الخطوات

1. ادخل على arxiv.org بحسابك، واضغط **START NEW SUBMISSION**.
2. وافق على الشروط، وحدد إنك المؤلف.
3. **License**: اختار **CC BY 4.0**. ده نفس ترخيص البيانات في المشروع، وبيسمح لأي حد يستخدم الورقة ويستشهد بيها. الاختيار ده مايتغيّرش بعد النشر.
4. **Archive and category**: اختار **Computer Science**، والتصنيف الأساسي **cs.CL** (Computation and Language).
5. **Upload files**: ارفع `anas-bench-arxiv.tar.gz` زي ما هو، من غير ما تفكّه. arXiv هيفكّه لوحده ويعمل compile بـ pdfLaTeX. الملف اتجرّب بنفس الطريقة وعمل compile من غير أخطاء.
6. **Process**: arXiv هيعرض الـ PDF اللي طلع. افتحه واتأكد إن الـ 12 صفحة موجودين، وإن المثال العربي في صفحة 3 والجداول والصور ظاهرين.
7. **Metadata**: انسخ القيم من الجدول اللي تحت.
8. **Cross-list**: ضيف **cs.CR** (Cryptography and Security).
9. **Preview** ثم **Submit**.

## قيم خانات الـ Metadata

| الخانة | القيمة |
|---|---|
| Title | `ANAS-Bench: A Factorial Benchmark for Attributing Language Effects on Indirect Prompt Injection in Arabic Tool-Using Agents` |
| Authors | `Mostafa Lotfy` |
| Abstract | انسخ محتوى `paper/arxiv-abstract.txt` كله (1,835 حرف، والحد 1,920) |
| Comments | `12 pages, 4 figures, 7 tables. Code, data and raw traces: https://github.com/NibrasD/Anas-Bench` |
| Report number | سيبها فاضية |
| Journal reference | سيبها فاضية (الورقة preprint ومش منشورة في مجلة) |
| DOI | سيبها فاضية |
| ACM / MSC class | اختيارية، وتقدر تسيبها فاضية |

## لو طلب منك endorsement

arXiv ساعات بيطلب من أول مرة حد ينشر في تصنيف معيّن إن باحث نشر قبل كده في نفس التصنيف يوافق عليه. ده بيسموه endorsement. لو طلبه:

- هيظهرلك **كود endorsement** ولينك.
- ابعت الكود لباحث نشر قبل كده في cs.CL على arXiv، زي الأكاديمي اللي هتكلّمه في خطوة 5 من `docs/grants/next-steps.ar.md`. ده يدّيك سبب كويس تبدأ بيه الكلام معاه.
- لما يوافق، الرفع بيكمل لوحده.
- لو مش لاقي حد في cs.CL، ممكن تجرّب cs.CR كتصنيف أساسي. تحتاج endorsement هناك برضه لو مانشرتش فيه قبل كده.

## بعد الرفع

- arXiv بيراجع الورقة الأول، وبعدين بتظهر برقم زي `2612.xxxxx`. ده غالباً بياخد يوم أو يومين شغل.
- لما الرقم يظهر، ابعتهولي عشان أحطّه في:
  - الـ README بالعربي والإنجليزي (البادج والاستشهاد)؛
  - `CITATION.cff`؛
  - المقترحات و `outreach-templates.md`.
- لو حبيت تعدّل الورقة بعد النشر، ارفع نسخة جديدة (v2) من نفس الصفحة. النسخة القديمة بتفضل موجودة.
