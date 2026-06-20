import json
from langchain_core.documents import Document


def load_knowledge_base(file_path="data/knowledge_base.json"):

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    documents = []

    # ১. Company info কে একটা Document বানাই
    company = data["company"]
    company_text = (
        f"Company: {company['name']}\n"
        f"About: {company['description']}\n"
        f"WhatsApp: {company['contact']['whatsapp_general']}\n"
        f"Syllabus: {company['contact']['syllabus_link']}\n"
        f"Demo class: {company['contact']['demo_class_link']}"
    )
    documents.append(Document(
        page_content=company_text,
        metadata={"category": "company", "id": "company_info"}
    ))

    # ২. প্রতিটা FAQ কে একটা Document বানাই
    for faq in data["faqs"]:
        # প্রশ্ন + উত্তর একসাথে — retrieval এ দুটোই কাজে লাগে
        content = f"Question: {faq['question']}\nAnswer: {faq['answer']}"
        documents.append(Document(
            page_content=content,
            metadata={"category": faq["category"], "id": faq["id"]}
        ))

    print(f" Loaded {len(documents)} documents from knowledge base")
    return documents


def load_course_info(file_path="data/courses.json"):
    """
    courses.json (dynamic data) পড়ে একটা text বানায়,
    যা সরাসরি prompt এ inject হবে (embed হবে না)।
    """
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    lines = []
    for course in data["courses"]:
        lines.append(f"Course: {course['name']}")
        lines.append(f"  Mentor: {course['mentor']}")
        lines.append(f"  Level: {course['level']}")
        lines.append(f"  Start date: {course['start_date']}")
        lines.append(f"  Regular price: {course['regular_price']} BDT")

        offer = course.get("offer", {})
        if offer.get("active"):
            lines.append(
                f"  CURRENT OFFER: {offer['name']} — "
                f"only {offer['offer_price']} BDT "
                f"({offer['discount_percent']}% off)"
            )

        inst = course.get("installment", {})
        if inst.get("available"):
            lines.append(f"  Installment: {inst['details']}")
        lines.append("")

    # Payment info
    pay = data["payment"]
    lines.append(f"Payment methods: {', '.join(pay['methods'])} ({pay['type']})")
    lines.append(f"Payment number: {pay['number']}")
    lines.append(f"After payment: {pay['after_payment']}")

    course_info = "\n".join(lines)
    return course_info


# Test
if __name__ == "__main__":
    docs = load_knowledge_base()
    print(f"\n--- Course Info (dynamic) ---")
    print(load_course_info())