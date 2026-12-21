# Intake: the photo and the 5 questions

Ask everything in one message, in simple Arabic, after `research.py init` and after reading the photo. Questions 1-3
always; 4 and 5 are chosen for this product and the student may skip them. Start the research without waiting for
the price or the proof: the report shows what is missing.

## The message

> «قبل ما أبدأ البحث، 5 أسئلة سريعة (آخر سؤالين اختياريين):
> 1) في أي دولة خليجية تبيع؟ (السعودية، الإمارات، الكويت، قطر، عُمان، البحرين)
> 2) كم السعر، ووش العرض؟ (سعر الحبة، عرض أكثر من حبة، التوصيل، الدفع عند الاستلام) وكم أقصى مبلغ تقدر تصرفه
>    في الإعلانات على الطلب الواحد؟
> 3) وش عندك إثبات؟ عدد الطلبات في الشهر، تقييمات، صور تعليقات أو محادثات عملاء. أرسل الموجود فقط.
> 4) <سؤال لهذا المنتج>
> 5) <سؤال لهذا المنتج>»

The last part of question 2 is the CPA target (Oussama, 2026-12-21): the most one order may cost in ads, in the ad
account's currency. Write it in `intake.cpa_target` (a number; null when the student doesn't know yet). The brief carries
it as `targets.cpa`, and `/launch iterate` reads every ad against it (`references/iterate.md`). When the student doesn't
know it, don't guess one: iterate asks again.

## The market sets the dialect

| Answer | Research country | Dialect of every ad line |
|---|---|---|
| السعودية | Ad Library: SA · Creative Center: Saudi Arabia | Saudi Gulf Arabic |
| الإمارات | AE · United Arab Emirates | the UAE's Gulf dialect |
| الكويت، قطر، عُمان، البحرين | KW, QA, OM, BH · Creative Center has none: the nearer of Saudi Arabia and the UAE, said in the report | that country's Gulf dialect |

Outside the GCC: launch is built and tested for GCC markets. Say so; if the student still wants it, research their
country the same way and say in the report's warnings that it is outside what the pack was built for.

## Choosing questions 4 and 5

Pick the two answers that would change the ads or the research most. Each comes from a rule the pack already has:

- **An ingredient or a claim the ads may lead with that the photo doesn't show.** An ad can't lead with what the pack
  and the landing page don't carry. Real case, «السكر الأمثل»: earlier ads led with berberine, and the photo listed
  gum arabic, olive leaf, anise and supporting herbs, no berberine. The product has it (Oussama, 2026-12-20): ask,
  never assume either way.
  > «البربرين مكتوب على العبوة أو في صفحة البيع؟»
- **The amount per serving, when the studies depend on the dose.** Studies on gum arabic gave 20-40 g; the ad must
  not suggest the product gives the studies' result if it gives far less.
  > «كم غرام <المكوّن> في الكوب / الحبة الواحدة؟»
- **Who it is for, when the photo doesn't say.** It sets the audience callout and the gender of every line (اطلبي for
  a women's product).
  > «المنتج للرجال، للنساء، أو للاثنين؟ وأي عمر تقريباً؟»
- **The landing page disclaimer, when the photo doesn't show it.** Without it, the disclaimer goes in the ad caption.
  > «صفحة البيع فيها تنبيه إنه مكمل غذائي ومو بديل عن العلاج؟»
- **How long it takes to work.** A product that needs time sells consistent use («على الأقل شهرين»).
  > «بعد كم يوم أو أسبوع يلاحظ العميل فرق، حسب كلام عملائك؟»
- **An ad that already worked for it.** It is the first thing to research and to iterate on.
  > «عندك إعلان سابق نجح لهذا المنتج؟ أرسله إذا موجود.»

Don't ask what the photo or the pack's product notes (`skills/*/references/products/`) already answer.
