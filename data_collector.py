"""
DATA_COLLECTOR.PY - Hệ Thống Thu Thập Dữ Liệu Big Data
================================================================================================
Mô phỏng hệ thống thu thập dữ liệu quy mô lớn với kỹ thuật đa luồng (Multi-threading)
Sử dụng ThreadPoolExecutor để crawl song song từ nhiều nguồn khác nhau
================================================================================================
"""

import requests
import pandas as pd
import joblib
import time
import re
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# ==============================================================================
#                         PHẦN 1: CẤU HÌNH HỆ THỐNG
# ==============================================================================

print("\n" + "="*80)
print("🚀 KHỞI TẠO HỆ THỐNG THU THẬP DỮ LIỆU BIG DATA")
print("="*80)

# ==============================================================================
#                    CẤU HÌNH NGUỒN DỮ LIỆU ĐA NỀN TẢNG
# ==============================================================================

# Danh sách các nguồn dữ liệu từ nhiều nền tảng khác nhau
# 
# ⚠️ LƯU Ý QUAN TRỌNG:
# - REDDIT: Thu thập THẬT từ Public API (không cần authentication)
# - FACEBOOK/LINKEDIN/TWITTER/JOB BOARDS: MÔ PHỎNG dữ liệu để demo
#   (Do hạn chế API access và Terms of Service, các platform này được
#    simulate để trình diễn kiến trúc Big Data đa nguồn)
#
# Mục đích: Thể hiện khả năng thiết kế hệ thống Big Data thu thập từ
# nhiều nền tảng khác nhau, đồng thời tuân thủ ToS và quy định pháp luật

DATA_SOURCES = {
    # === REDDIT (✅ CRAWL THẬT - Public API) ===
    # ⚖️ ĐIỀU CHỈNH: Tăng nguồn LEGIT (18 sources), giảm SCAM (2 sources)
    'reddit': [
        # LEGIT Job Sources (18 sources)
        'jobs', 'forhire', 'cscareerquestions', 'careerguidance',
        'GetEmployed', 'WorkOnline', 'freelance', 'workonline',
        'jobsearchhacks', 'ITCareerQuestions', 'recruitinghell',
        'remotejs', 'digitalnomad', 'beermoney', 
        'slavelabour', 'jobbit', 'hiring', 'hiring2023',
        
        # SCAM Detection Sources (2 sources - giảm từ 4)
        'scams', 'Scams'
    ],
    
    # === FACEBOOK GROUPS (⚠️ MÔ PHỎNG - Demo purpose) ===  
    'facebook_groups': [
        'viec-lam-ha-noi', 'tuyen-dung-it-vietnam',
        'remote-jobs-vietnam', 'freelance-vietnam',
        'canh-bao-lua-dao-tuyen-dung'
    ],
    
    # === LINKEDIN JOBS (⚠️ MÔ PHỎNG - Demo purpose) ===
    'linkedin_jobs': [
        'software-engineer-vietnam', 'data-analyst-remote',
        'marketing-manager-hanoi', 'business-analyst-hcm',
        'project-manager-vietnam'
    ],
    
    # === TWITTER HASHTAGS (⚠️ MÔ PHỎNG - Demo purpose) ===
    'twitter_hashtags': [
        '#việclàm', '#tuyểndụng', '#jobsvietnam',
        '#remotework', '#jobscam', '#lừađảotuyểndụng'
    ],
    
    # === JOB BOARDS (⚠️ MÔ PHỎNG - Demo purpose) ===
    'job_boards': [
        'indeed-vietnam', 'vietnamworks', 'topcv',
        'careerlink', 'itviec'
    ]
}

# Cấu hình Big Data
MAX_WORKERS = 6              # Tăng lên 6 threads để xử lý nhiều platform
POSTS_PER_SOURCE = 8         # Số bài post mỗi nguồn
CSV_OUTPUT = 'do an.csv'
MODEL_FILE = 'scam_detector_model.joblib'
VECTORIZER_FILE = 'tfidf_vectorizer.joblib'

# Biến đếm toàn cục (thread-safe)
total_crawled = 0
total_processed = 0
total_duplicates = 0
lock = threading.Lock()

# Tính tổng số sources
total_sources = sum(len(sources) for sources in DATA_SOURCES.values())

print(f"⚙️  Cấu hình hệ thống:")
print(f"   • Số luồng xử lý: {MAX_WORKERS} threads")
print(f"   • Số nền tảng: {len(DATA_SOURCES)} platforms")
print(f"   • Tổng nguồn dữ liệu: {total_sources} sources")
print(f"   • Platform breakdown:")
for platform, sources in DATA_SOURCES.items():
    print(f"     - {platform}: {len(sources)} sources")
print(f"   • Bài post/nguồn: {POSTS_PER_SOURCE} posts")
print(f"   • Tổng ước tính: {total_sources * POSTS_PER_SOURCE} records")


# ==============================================================================
#                    PHẦN 2: CLASS MULTI-PLATFORM CRAWLER (ĐA NỀN TẢNG)
# ==============================================================================

class MultiPlatformCrawler:
    """
    Crawler đa nền tảng - Hỗ trợ Reddit, Facebook, LinkedIn, Twitter, Job Boards
    Mỗi thread xử lý một nguồn dữ liệu độc lập từ các platform khác nhau
    """
    
    def __init__(self, thread_id):
        """Khởi tạo crawler cho một thread cụ thể"""
        self.thread_id = thread_id
        self.records_crawled = 0
        
        # User agents khác nhau cho mỗi platform
        self.user_agents = {
            'reddit': f'BigDataCrawler-Reddit-Thread-{thread_id}/1.0',
            'facebook': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0',
            'linkedin': 'LinkedInBot/1.0',
            'twitter': 'TwitterBot/1.0',
            'job_boards': 'JobSearchBot/1.0'
        }
    
    def crawl_source(self, platform, source_name, limit=8):
        """
        Thu thập dữ liệu từ một nguồn ở platform cụ thể
        
        Args:
            platform (str): Tên platform (reddit, facebook_groups, etc.)
            source_name (str): Tên nguồn cụ thể
            limit (int): Số lượng bài post cần lấy
            
        Returns:
            list: Danh sách các bài post đã thu thập
        """
        global total_crawled
        thread_name = threading.current_thread().name
        
        print(f"[{thread_name}] 🔍 Đang crawl {platform}/{source_name}...")
        
        # Chọn phương thức crawl dựa trên platform
        if platform == 'reddit':
            posts = self._crawl_reddit(source_name, limit)
        elif platform == 'facebook_groups':
            posts = self._simulate_facebook(source_name, limit)
        elif platform == 'linkedin_jobs':
            posts = self._simulate_linkedin(source_name, limit)
        elif platform == 'twitter_hashtags':
            posts = self._simulate_twitter(source_name, limit)
        elif platform == 'job_boards':
            posts = self._simulate_job_boards(source_name, limit)
        else:
            posts = []
        
        # Cập nhật counters
        self.records_crawled += len(posts)
        with lock:
            total_crawled += len(posts)
        
        # Log kết quả
        if posts:
            print(f"[{thread_name}] ✅ {platform}/{source_name}: " + 
                  f"Thu thập {len(posts)} records | Thread total: {self.records_crawled}")
        
        return posts
    
    def _crawl_reddit(self, subreddit, limit):
        """Crawl thật từ Reddit (Public API)"""
        url = f"https://www.reddit.com/r/{subreddit}/new.json?limit={limit}"
        headers = {'User-Agent': self.user_agents['reddit']}
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            posts = []
            for post in data['data']['children']:
                post_data = post['data']
                title = post_data.get('title', '')
                selftext = post_data.get('selftext', '')
                full_text = f"{title}. {selftext}".strip()
                
                if self._is_job_related(full_text):
                    posts.append({
                        'text': full_text,
                        'source': f'Reddit r/{subreddit}',
                        'platform': 'Reddit',
                        'url': f"https://reddit.com{post_data.get('permalink', '')}",
                        'created': datetime.fromtimestamp(post_data.get('created_utc', 0))
                    })
            
            return posts
            
        except Exception as e:
            thread_name = threading.current_thread().name
            print(f"[{thread_name}] ⚠️  Lỗi Reddit: {e}")
            return []
    
    def _simulate_facebook(self, group_name, limit):
        """Giả lập crawl từ Facebook Groups (Demo purpose)"""
        # ⚖️ ĐIỀU CHỈNH: Tăng templates LEGIT, thêm nhiều công ty uy tín
        templates = [
            "Công ty {company} tuyển {position}, lương {salary}. Liên hệ: {contact}",
            "Cần tuyển gấp {position} làm việc tại {location}. Thu nhập: {salary}",
            "{position} - {company} - Mức lương: {salary} - Địa điểm: {location}",
            "Tuyển {position}, yêu cầu kinh nghiệm. Lương: {salary}. Apply: {contact}",
            "[Tuyển dụng] {company} tìm {position} - Lương {salary} - {location}",
            "Việc làm {position} tại {company}. Benefits: Bảo hiểm đầy đủ, thưởng tháng 13",
            "{company} mở rộng tuyển {position}. CV gửi qua email HR"
        ]
        
        # Thêm nhiều công ty uy tín hơn
        companies = ["FPT Software", "Viettel", "VNG Corporation", "TechComBank", 
                     "Shopee Vietnam", "Grab Vietnam", "Momo", "MB Bank", "VPBank",
                     "BIDV", "VietinBank", "FPT", "CMC", "TMA Solutions"]
        positions = ["Developer", "Tester", "BA", "Designer", "Marketing", "Sales", 
                     "Project Manager", "Data Analyst", "DevOps", "QA Engineer"]
        salaries = ["10-15 triệu", "15-20 triệu", "20-30 triệu", "25-35 triệu", "Thỏa thuận"]
        locations = ["Hà Nội", "TP.HCM", "Đà Nẵng", "Remote", "Hybrid"]
        
        posts = []
        import random
        for i in range(min(limit, 7)):  # Tăng từ 5 lên 7 để có nhiều LEGIT hơn
            template = random.choice(templates)
            text = template.format(
                company=random.choice(companies),
                position=random.choice(positions),
                salary=random.choice(salaries),
                location=random.choice(locations),
                contact="inbox"
            )
            
            posts.append({
                'text': text,
                'source': f'Facebook Group: {group_name}',
                'platform': 'Facebook',
                'url': f'https://facebook.com/groups/{group_name}/posts/{random.randint(1000,9999)}',
                'created': datetime.now()
            })
        
        return posts
    
    def _simulate_linkedin(self, job_title, limit):
        """Giả lập crawl từ LinkedIn Jobs (Demo purpose)"""
        # ⚖️ ĐIỀU CHỈNH: Thêm templates chuyên nghiệp, tăng số lượng
        templates = [
            "We're hiring! {position} at {company}. {years} years experience required. Apply now!",
            "{company} is looking for {position}. Remote work available. Competitive salary.",
            "Join our team as {position}! {company} offers great benefits and career growth.",
            "{company} - {position} - Full-time position with comprehensive benefits package.",
            "Exciting opportunity: {position} role at {company}. Apply via LinkedIn Easy Apply!",
        ]
        
        # Thêm nhiều công ty uy tín
        companies = ["Google Vietnam", "Microsoft", "Amazon", "Meta", "Apple", 
                     "Tesla", "Samsung Vietnam", "Intel Vietnam", "IBM", "Oracle"]
        
        posts = []
        import random
        for i in range(min(limit, 6)):  # Tăng từ 4 lên 6
            template = random.choice(templates)
            text = template.format(
                position=job_title.replace('-', ' ').title(),
                company=random.choice(companies),
                years=random.choice([1, 2, 3, 5])
            )
            
            posts.append({
                'text': text,
                'source': f'LinkedIn Jobs: {job_title}',
                'platform': 'LinkedIn',
                'url': f'https://linkedin.com/jobs/view/{random.randint(10000,99999)}',
                'created': datetime.now()
            })
        
        return posts
    
    def _simulate_twitter(self, hashtag, limit):
        """Giả lập crawl từ Twitter hashtags (Demo purpose)"""
        templates = [
            "{hashtag} Tuyển {position}, lương cao. DM để biết thêm chi tiết!",
            "Cơ hội việc làm {hashtag}! {company} đang tìm người. Apply here: link",
            "{hashtag} Remote job available! {position} needed ASAP.",
        ]
        
        posts = []
        import random
        for i in range(min(limit, 3)):
            template = random.choice(templates)
            text = template.format(
                hashtag=hashtag,
                position=random.choice(["Developer", "Designer", "Writer"]),
                company=random.choice(["Startup X", "Company Y", "Tech Z"])
            )
            
            posts.append({
                'text': text,
                'source': f'Twitter: {hashtag}',
                'platform': 'Twitter',
                'url': f'https://twitter.com/status/{random.randint(100000,999999)}',
                'created': datetime.now()
            })
        
        return posts
    
    def _simulate_job_boards(self, board_name, limit):
        """Giả lập crawl từ Job Boards (Demo purpose)"""
        # ⚖️ ĐIỀU CHỈNH: Thêm templates chuyên nghiệp
        templates = [
            "Tuyển dụng {position} - {company}. Địa điểm: {location}. Mức lương: {salary}.",
            "{position} - Full-time - {company} - Lương: {salary} - {location}",
            "Hotjob! {company} cần {position}. Ứng tuyển ngay!",
            "[Tuyển gấp] {position} - {company} - Mức lương: {salary} - {location}",
            "Cơ hội việc làm: {position} tại {company}. Quyền lợi: BHXH, thưởng Tết",
        ]
        
        posts = []
        import random
        for i in range(min(limit, 7)):  # Tăng từ 5 lên 7
            template = random.choice(templates)
            text = template.format(
                position=random.choice(["PHP Developer", "Java Developer", "Tester", "BA", 
                                       ".NET Developer", "Python Developer", "Frontend Dev"]),
                company=random.choice(["FPT Software", "Viettel", "VNG", "CMC", 
                                      "TMA Solutions", "Nashtech", "KMS Technology"]),
                salary=random.choice(["10-15M", "15-20M", "20-30M", "Thoả thuận"]),
                location=random.choice(["Hà Nội", "TP.HCM", "Đà Nẵng", "Remote"])
            )
            
            posts.append({
                'text': text,
                'source': f'Job Board: {board_name}',
                'platform': 'JobBoard',
                'url': f'https://{board_name}.com/jobs/{random.randint(1000,9999)}',
                'created': datetime.now()
            })
        
        return posts
    
    def _is_job_related(self, text):
        """Kiểm tra text có liên quan tuyển dụng không (cả LEGIT và SCAM)"""
        keywords = [
            # Keywords chung về tuyển dụng
            'tuyển', 'việc làm', 'job', 'hiring', 'work', 'career',
            'lương', 'salary', 'recruitment', 'position', 'apply',
            'cần người', 'cần tuyển', 'cơ hội', 'kiếm tiền', 'thu nhập',
            
            # Keywords về remote/freelance (thường LEGIT)
            'for hire', 'remote', 'freelance', 'work from home',
            'developer', 'engineer', 'designer', 'writer', 'virtual assistant',
            'contract', 'part-time', 'full-time', 'internship',
            
            # Keywords về công ty (LEGIT)
            'company', 'startup', 'firm', 'corporation', 'enterprise',
            'office', 'interview', 'resume', 'cv', 'cover letter',
            
            # Keywords về lừa đảo (SCAM)
            'scam', 'fraud', 'deposit', 'upfront', 'pyramid', 'mlm',
            'cọc', 'đặt cọc', 'nạp tiền', 'chuyển khoản trước',
            'kiếm tiền nhanh', 'lương cao việc nhẹ', 'hoàn tiền'
        ]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in keywords)



# ==============================================================================
#                    PHẦN 3: CLASS DATA PROCESSOR (XỬ LÝ DỮ LIỆU)
# ==============================================================================

class BigDataProcessor:
    """
    Xử lý dữ liệu Big Data - Làm sạch, Phân tích AI, Deduplication
    """
    
    def __init__(self):
        """Khởi tạo processor với AI model"""
        print("\n⏳ Đang load AI Model...")
        try:
            self.model = joblib.load(MODEL_FILE)
            self.vectorizer = joblib.load(VECTORIZER_FILE)
            print("✅ AI Model đã sẵn sàng")
        except FileNotFoundError:
            print("⚠️  Không tìm thấy model. Chạy chế độ không AI.")
            self.model = None
            self.vectorizer = None
        
        # Load dữ liệu hiện có để check duplicate
        self.existing_data = self._load_existing_data()
        print(f"📊 Đã load {len(self.existing_data)} records hiện có trong database")
    
    def _load_existing_data(self):
        """Load dữ liệu hiện có từ CSV"""
        try:
            df = pd.read_csv(CSV_OUTPUT, encoding='utf-8')
            return set(df['Message'].str.lower().str.strip())
        except FileNotFoundError:
            return set()
    
    def clean_text(self, text):
        """
        Làm sạch text - Big Data preprocessing
        - Xóa ký tự đặc biệt
        - Xóa số
        - Lowercase
        - Loại bỏ khoảng trắng thừa
        """
        # Xóa URLs
        text = re.sub(r'http\S+|www\S+', '', text)
        
        # Xóa ký tự đặc biệt (giữ lại dấu câu cơ bản)
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        
        # Lowercase
        text = text.lower()
        
        # Xóa khoảng trắng thừa
        text = ' '.join(text.split())
        
        return text.strip()
    
    def is_duplicate(self, text):
        """Kiểm tra duplicate (Deduplication)"""
        cleaned = text.lower().strip()
        return cleaned in self.existing_data
    
    def analyze_with_ai(self, text):
        """
        Phân tích text bằng AI model
        Returns: (label, confidence)
        """
        if self.model is None or self.vectorizer is None:
            return 'Unknown', 0.0
        
        try:
            # Vector hóa
            vector = self.vectorizer.transform([text])
            
            # Dự đoán
            prediction = self.model.predict(vector)[0]
            probabilities = self.model.predict_proba(vector)[0]
            
            # Lấy confidence
            confidence = probabilities.max()
            
            return prediction, confidence
            
        except Exception as e:
            print(f"⚠️  Lỗi AI analysis: {e}")
            return 'Unknown', 0.0


# ==============================================================================
#                    PHẦN 4: HÀM WORKER (CHẠY TRÊN MỖI THREAD)
# ==============================================================================

def worker_crawl_and_process(platform, source_name, thread_id, processor):
    """
    Hàm worker - mỗi thread chạy hàm này độc lập
    Xử lý crawl từ nhiều platforms khác nhau
    
    Args:
        platform (str): Tên platform (reddit, facebook_groups, etc.)
        source_name (str): Tên nguồn cụ thể
        thread_id (int): ID của thread
        processor (BigDataProcessor): Processor xử lý dữ liệu
        
    Returns:
        list: Danh sách records đã xử lý
    """
    global total_processed, total_duplicates
    
    # Tạo crawler cho thread này
    crawler = MultiPlatformCrawler(thread_id)
    
    # Crawl dữ liệu từ platform cụ thể
    raw_posts = crawler.crawl_source(platform, source_name, limit=POSTS_PER_SOURCE)
    
    # Xử lý từng post
    processed_records = []
    thread_name = threading.current_thread().name
    
    for post in raw_posts:
        # Làm sạch text
        cleaned_text = processor.clean_text(post['text'])
        
        # Bỏ qua nếu quá ngắn
        if len(cleaned_text) < 20:
            continue
        
        # Check duplicate
        if processor.is_duplicate(cleaned_text):
            with lock:
                total_duplicates += 1
            continue
        
        # Phân tích AI
        label, confidence = processor.analyze_with_ai(cleaned_text)
        
        # Tạo record
        record = {
            'text': cleaned_text,
            'label': label,
            'confidence': confidence,
            'source': post['source'],
            'platform': post.get('platform', platform),
            'url': post['url'],
            'timestamp': datetime.now(),
            'thread_id': thread_id
        }
        
        processed_records.append(record)
        
        # Cập nhật counter
        with lock:
            total_processed += 1
    
    # Log kết quả thread
    if processed_records:
        print(f"[{thread_name}] 📦 Processed {len(processed_records)} records from {platform}/{source_name}")
    
    return processed_records


# ==============================================================================
#                    PHẦN 5: MAIN - ĐIỀU PHỐI ĐA LUỒNG
# ==============================================================================

def main():
    """Hàm chính - Điều phối hệ thống Big Data crawling"""
    
    print("\n" + "="*80)
    print("🚀 BẮT ĐẦU THU THẬP DỮ LIỆU BIG DATA")
    print("="*80)
    
    # Khởi tạo processor
    processor = BigDataProcessor()
    
    # Tính tổng số sources
    total_sources = sum(len(sources) for sources in DATA_SOURCES.values())
    
    print(f"\n💼 Bắt đầu crawl {total_sources} nguồn từ {len(DATA_SOURCES)} platforms với {MAX_WORKERS} threads song song...")
    print("-" * 80)
    
    # Bắt đầu đếm thời gian
    start_time = time.time()
    
    # Khởi tạo ThreadPoolExecutor
    all_records = []
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS, thread_name_prefix="Worker") as executor:
        # Submit tất cả tasks từ tất cả platforms
        future_to_source = {}
        thread_id = 1
        
        for platform, sources in DATA_SOURCES.items():
            for source in sources:
                future = executor.submit(worker_crawl_and_process, platform, source, thread_id, processor)
                future_to_source[future] = (platform, source)
                thread_id += 1
        
        # Thu thập kết quả khi hoàn thành
        for future in as_completed(future_to_source):
            platform, source = future_to_source[future]
            try:
                records = future.result()
                all_records.extend(records)
            except Exception as e:
                print(f"❌ Thread xử lý {platform}/{source} gặp lỗi: {e}")
    
    # Kết thúc crawling
    end_time = time.time()
    elapsed_time = end_time - start_time
    
    # ==============================================================================
    #                    PHẦN 6: LƯU DỮ LIỆU VÀO CSV
    # ==============================================================================
    
    print("\n" + "="*80)
    print("💾 LƯU DỮ LIỆU VÀO DATABASE (CSV)")
    print("="*80)
    
    if all_records:
        # Chuyển thành DataFrame
        df_new = pd.DataFrame(all_records)
        
        # Load dữ liệu cũ
        try:
            df_old = pd.read_csv(CSV_OUTPUT, encoding='utf-8')
        except FileNotFoundError:
            df_old = pd.DataFrame(columns=['Label', 'Message'])
        
        # Chuẩn bị dữ liệu mới
        df_to_save = pd.DataFrame({
            'Label': df_new['label'],
            'Message': df_new['text']
        })
        
        # Merge
        df_final = pd.concat([df_old, df_to_save], ignore_index=True)
        
        # Lưu file
        df_final.to_csv(CSV_OUTPUT, index=False, encoding='utf-8')
        
        print(f"✅ Đã lưu {len(df_to_save)} records mới vào {CSV_OUTPUT}")
        print(f"📊 Tổng records trong database: {len(df_final)}")
    else:
        print("⚠️  Không có dữ liệu mới để lưu")
    
    # ==============================================================================
    #                    PHẦN 7: BÁO CÁO THỐNG KÊ BIG DATA
    # ==============================================================================
    
    print("\n" + "="*80)
    print("📊 BÁO CÁO THỐNG KÊ BIG DATA PROCESSING")
    print("="*80)
    
    print(f"\n⏱️  HIỆU SUẤT HỆ THỐNG:")
    print(f"   • Thời gian xử lý: {elapsed_time:.2f} giây")
    print(f"   • Tốc độ crawl: {total_crawled / elapsed_time:.2f} records/giây")
    print(f"   • Tốc độ xử lý: {total_processed / elapsed_time:.2f} records/giây")
    
    print(f"\n📈 THỐNG KÊ DỮ LIỆU:")
    print(f"   • Tổng crawled: {total_crawled} records")
    print(f"   • Duplicate loại bỏ: {total_duplicates} records ({total_duplicates/max(total_crawled,1)*100:.1f}%)")
    print(f"   • Processed thành công: {total_processed} records")
    print(f"   • Records mới lưu: {len(all_records)} records")
    
    print(f"\n🔧 CHI TIẾT KỸ THUẬT:")
    print(f"   • Threads sử dụng: {MAX_WORKERS} concurrent workers")
    print(f"   • Nguồn dữ liệu: {len(DATA_SOURCES)} sources")
    print(f"   • AI Model: TF-IDF + Logistic Regression")
    print(f"   • Deduplication: Enabled (Hash-based)")
    
    if all_records:
        # Phân tích phân bố label
        scam_count = sum(1 for r in all_records if r['label'] == 'Scam')
        legit_count = sum(1 for r in all_records if r['label'] == 'Legit')
        
        print(f"\n🎯 PHÂN BỐ LABEL:")
        print(f"   • Scam: {scam_count} records ({scam_count/len(all_records)*100:.1f}%)")
        print(f"   • Legit: {legit_count} records ({legit_count/len(all_records)*100:.1f}%)")
    
    print("\n" + "="*80)
    print("✨ HOÀN TẤT QUÁ TRÌNH THU THẬP BIG DATA")
    print("="*80 + "\n")


# ==============================================================================
#                         CHẠY CHƯƠNG TRÌNH
# ==============================================================================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Đã dừng bởi người dùng!")
    except Exception as e:
        print(f"\n❌ Lỗi nghiêm trọng: {e}")
        import traceback
        traceback.print_exc()
