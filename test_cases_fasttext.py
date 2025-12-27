"""
Test cases đặc biệt cho FastText
Tập trung vào khả năng xử lý:
- Teencode (chữ lặp nhiều lần)
- Typos (lỗi chính tả)
- Slang (từ lóng)
- Semantic variations (biến thể ngữ nghĩa)
"""

# Các test case cho Job Scam Detection
TEST_CASES = {
    "teencode_scam": [
        "Tuyển dụngggg lươngggg caoooooo",
        "Việc nhẹẹẹẹ lươngggg khủngggg",
        "Tuyển nữ sinhhhhh viênnnn",
        "Làm tạiii nhàààà lươngggg trăm triệuuuu",
        "Không cần kinhhhhh nghiệmmmmm",
        "Thu nhậppppp khủngggggg",
        "Cơ hộiiii vàngggg",
        "Đăng kýyyy ngayyyy",
    ],
    
    "typos_scam": [
        "tuyen dung luong cao",
        "viec lam khong kinh nghiem",
        "thu nhap lon",
        "lam tai nha luong cao",
        "tuyen gap luong ngay",
        "khong can ho so",
    ],
    
    "slang_scam": [
        "Lương bá đạo",
        "Việc cực ngon",
        "Tuyển cực gấp xịn sò",
        "Lương khủng bao",
        "Việc nhẹ như không",
        "Ăn lương nằm chơi",
    ],
    
    "semantic_variations_scam": [
        "Thu nhập cao không cần kinh nghiệm",  # "lương" -> "thu nhập"
        "Đãi ngộ cực tốt cho người mới",  # "lương cao" -> "đãi ngộ tốt"
        "Cơ hội kiếm tiền dễ dàng",  # variation
        "Công việc đơn giản mức lương hấp dẫn",
        "Tuyển nhân sự làm online tại nhà",
    ],
    
    "mixed_scam": [
        "Tuyeeeen dụng thu nhậppp 20 triệuuuu khôngggg cần cv",
        "Việcc làmmm tạiii nhàààà lươngggg khủnggggg bá đạooo",
        "Cơ hộiiiii vànggg thu nhập lớnnnn không kinhhh nghiệmmmm",
    ],
    
    "teencode_legit": [
        "Công tyyyy ABC tuyểnnn nhân viênnnn kế toánnn có chứngggg chỉiii",
        "Cần thợoooo điệnnn có bằngggg nghềềề",
        "Tuyển lập trìnhhhh viênnnn Python có kinhhh nghiệmmmm 2 nămmmm",
    ],
    
    "typos_legit": [
        "cong ty tuyen ke toan",
        "can lap trinh vien co kinh nghiem",
        "tuyen nhan vien ban hang full time",
    ],
    
    "semantic_variations_legit": [
        "Công ty tuyển nhân viên có bằng cấp",
        "Cần người có chuyên môn",
        "Tuyển dụng vị trí yêu cầu kinh nghiệm",
        "Ứng viên cần có kỹ năng chuyên môn",
    ],
}

# OOV (Out of Vocabulary) - Từ mới hoàn toàn
OOV_TESTS = {
    "new_scam_words": [
        "Làm việc kiếm crypto dễ dàng",  # crypto là từ mới
        "Mining Bitcoin tại nhà lương cao",
        "Airdrop NFT không cần vốn",
    ],
    "new_legit_words": [
        "Tuyển DevOps Engineer có kinh nghiệm K8s",
        "Cần UI/UX Designer thành thạo Figma",
        "Tuyển Data Scientist biết TensorFlow",
    ]
}

# Expected labels
EXPECTED_LABELS = {
    "teencode_scam": "Scam",
    "typos_scam": "Scam",
    "slang_scam": "Scam",
    "semantic_variations_scam": "Scam",
    "mixed_scam": "Scam",
    "teencode_legit": "Legit",
    "typos_legit": "Legit",
    "semantic_variations_legit": "Legit",
}

# OOV expected labels
OOV_EXPECTED = {
    "new_scam_words": "Scam",
    "new_legit_words": "Legit",
}

def get_all_test_cases():
    """Lấy tất cả test cases dưới dạng list of dict."""
    all_cases = []
    
    for category, texts in TEST_CASES.items():
        expected = EXPECTED_LABELS.get(category, "Unknown")
        for text in texts:
            all_cases.append({
                "text": text,
                "expected": expected,
                "category": category
            })
    
    # Add OOV tests
    for category, texts in OOV_TESTS.items():
        expected = OOV_EXPECTED.get(category, "Unknown")
        for text in texts:
            all_cases.append({
                "text": text,
                "expected": expected,
                "category": f"oov_{category}"
            })
    
    return all_cases

if __name__ == "__main__":
    # Demo: In ra tất cả test cases
    print("=" * 80)
    print("FASTTEXT TEST CASES")
    print("=" * 80)
    
    all_cases = get_all_test_cases()
    
    print(f"\nTổng số test cases: {len(all_cases)}\n")
    
    for i, case in enumerate(all_cases, 1):
        print(f"{i}. [{case['category']}] ({case['expected']})")
        print(f"   {case['text']}")
        print()
    
    # Thống kê
    print("=" * 80)
    print("THỐNG KÊ")
    print("=" * 80)
    
    categories = {}
    for case in all_cases:
        cat = case['category']
        categories[cat] = categories.get(cat, 0) + 1
    
    for cat, count in sorted(categories.items()):
        print(f"  • {cat}: {count} cases")
    
    scam_count = sum(1 for c in all_cases if c['expected'] == 'Scam')
    legit_count = sum(1 for c in all_cases if c['expected'] == 'Legit')
    
    print(f"\n  • Total Scam cases: {scam_count}")
    print(f"  • Total Legit cases: {legit_count}")
