"""Import CSV data into SQLite and seed default data."""
import csv
import os
from .database import get_conn, init_db, get_rules_dir


def load_score_segments(csv_path: str, year: int, category: str) -> int:
    """Load 一分一段表 from CSV. Returns count of rows inserted."""
    conn = get_conn()
    conn.execute("DELETE FROM score_segment WHERE year=? AND category=?", (year, category))
    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            score = int(row.get('分数', row.get('score', 0)))
            rank = int(row.get('累计人数', row.get('rank', 0)))
            seg_count = int(row.get('段人数', row.get('segment_count', 0)))
            rows.append((year, category, score, rank, seg_count))
    conn.executemany(
        "INSERT INTO score_segment (year, category, score, rank, segment_count) VALUES (?,?,?,?,?)",
        rows
    )
    conn.commit()
    conn.close()
    return len(rows)


def load_batch_lines(csv_path: str, year: int, category: str) -> int:
    """Load batch cutoff lines from CSV."""
    conn = get_conn()
    conn.execute("DELETE FROM batch_line WHERE year=? AND category=?", (year, category))
    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch = row.get('批次', row.get('batch', ''))
            score = int(row.get('分数线', row.get('score', 0)))
            rows.append((year, category, batch, score))
    conn.executemany(
        "INSERT INTO batch_line (year, category, batch, score) VALUES (?,?,?,?)",
        rows
    )
    conn.commit()
    conn.close()
    return len(rows)


def load_schools(csv_path: str) -> int:
    """Load school info from CSV."""
    conn = get_conn()
    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append((
                row.get('name', ''), row.get('city', ''),
                row.get('province', '河南'), row.get('level', '普通'),
                row.get('school_type', '综合'), row.get('website', '')
            ))
    conn.executemany(
        "INSERT OR IGNORE INTO school (name,city,province,level,school_type,website) VALUES (?,?,?,?,?,?)",
        rows
    )
    conn.commit()
    conn.close()
    return len(rows)


def load_majors(csv_path: str) -> int:
    """Load major info from CSV."""
    conn = get_conn()
    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append((
                row.get('name', ''),
                row.get('category', ''),
                int(row.get('degree_years', 4)),
                int(row.get('degree_binding', 5)),
                row.get('degree_binding_note', ''),
                row.get('description', ''),
                int(row.get('ai_replace_risk', 3)),
                int(row.get('avg_salary', 0)) if row.get('avg_salary') else None,
            ))
    conn.executemany(
        """INSERT OR IGNORE INTO major (name,category,degree_years,degree_binding,degree_binding_note,description,ai_replace_risk,avg_salary)
           VALUES (?,?,?,?,?,?,?,?)""",
        rows
    )
    conn.commit()
    conn.close()
    return len(rows)


def load_admissions(csv_path: str, year: int, category: str) -> int:
    """Load school admission scores from CSV."""
    conn = get_conn()
    conn.execute("DELETE FROM school_admission WHERE year=? AND category=?", (year, category))
    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get('school_name', row.get('院校名称', ''))
            min_score = int(row.get('min_score', row.get('最低分', 0)))
            min_rank_val = int(row.get('min_rank', row.get('最低位次', 0)))
            batch = row.get('batch', row.get('批次', '本科一批'))
            cur = conn.execute("SELECT id FROM school WHERE name=?", (name,))
            result = cur.fetchone()
            school_id = result['id'] if result else 0
            rows.append((year, school_id, name, category, batch, min_score, min_rank_val))
    conn.executemany(
        "INSERT INTO school_admission (year,school_id,school_name,category,batch,min_score,min_rank) VALUES (?,?,?,?,?,?,?)",
        rows
    )
    conn.commit()
    conn.close()
    return len(rows)


def ensure_seed_data() -> None:
    """Initialize DB and insert seed data if empty."""
    init_db()
    conn = get_conn()
    count = conn.execute("SELECT COUNT(*) FROM major").fetchone()[0]
    conn.close()
    if count > 0:
        _fix_2025_batch_lines()  # Always correct 2025 batch lines
        return

    seed_majors = [
        ('计算机科学与技术', '工学', 4, 9, '强烈建议985/211或对编程有强烈兴趣', '计算机硬件与软件基础理论', 5, 120000),
        ('软件工程', '工学', 4, 8, '建议985/211本科，普通本科与培训班竞争激烈', '软件开发与项目管理', 6, 110000),
        ('数据科学与大数据技术', '工学', 4, 8, '新兴专业，名校背景更有竞争力', '大数据处理与分析', 4, 105000),
        ('人工智能', '工学', 4, 9, '顶级名校才值得读，普通院校师资不足', 'AI算法与机器学习', 3, 130000),
        ('临床医学', '医学', 5, 10, '非985/211医学院慎选，规培周期长', '疾病诊断与治疗', 2, 80000),
        ('口腔医学', '医学', 5, 7, '专业门槛高，就业面宽，学历要求相对灵活', '口腔疾病诊疗', 2, 95000),
        ('法学', '法学', 4, 8, '法考通过率与院校高度相关，普通院校就业压力大', '法律理论与实务', 7, 70000),
        ('金融学', '经济学', 4, 8, '名校金融才有投行机会，普通院校多去银行柜员', '金融市场与投资', 7, 90000),
        ('会计学', '管理学', 4, 5, '本科学历够用，CPA比学校重要', '财务核算与审计', 8, 65000),
        ('土木工程', '工学', 4, 4, '行业下行，学历绑定低但就业环境差', '建筑与基础设施设计施工', 6, 60000),
        ('机械设计制造及其自动化', '工学', 4, 4, '传统工科，就业面宽薪资中等', '机械设计与制造工艺', 7, 65000),
        ('电气工程及其自动化', '工学', 4, 5, '电网对口，二本也有机会进国家电网', '电力系统与自动化', 4, 75000),
        ('电子信息工程', '工学', 4, 6, '硬件方向比软件方向更需要名校', '电子电路与信号处理', 5, 80000),
        ('通信工程', '工学', 4, 6, '三大运营商校招看重学校层次', '通信系统与网络', 5, 80000),
        ('汉语言文学', '文学', 4, 3, '考公考编万金油，就业不挑学历但薪资偏低', '语言文学研究', 9, 50000),
        ('英语', '文学', 4, 3, '纯语言专业受AI冲击大，建议辅修其他专业', '英语语言与文学', 9, 50000),
        ('市场营销', '管理学', 4, 2, '学历完全不绑定，经验比学历重要', '市场策划与品牌管理', 9, 55000),
        ('电子商务', '管理学', 4, 2, '门槛低，实战比学历重要', '电商运营与管理', 8, 55000),
        ('护理学', '医学', 4, 4, '学历绑定低，就业率高但工作强度大', '临床护理', 2, 60000),
        ('数学与应用数学', '理学', 4, 7, '纯数学就业面窄，需读研，名校更有优势', '数学理论与应用', 5, 70000),
        ('物理学', '理学', 4, 8, '建议读研读博，本科直接就业难', '物理理论与实验', 3, 65000),
        ('化学工程与工艺', '工学', 4, 5, '化工厂多在偏远地区，工作环境需考虑', '化工生产与设计', 6, 60000),
        ('建筑学', '工学', 5, 7, '行业周期性强，名校+作品集才有好出路', '建筑设计与规划', 5, 75000),
        ('新闻传播学', '文学', 4, 4, '传统媒体萎缩，新媒体不挑学历', '新闻采编与传播', 9, 55000),
        ('工商管理', '管理学', 4, 3, '万金油但啥都不精，建议选具体方向', '企业管理理论', 8, 60000),
        ('师范类—数学', '教育学', 4, 5, '公费师范生有编制包分配，非公费需考研', '中学数学教育', 3, 55000),
        ('师范类—语文', '教育学', 4, 5, '公费师范生有编制包分配，就业稳定', '中学语文教育', 4, 55000),
        ('材料科学与工程', '工学', 4, 6, '天坑专业之首，读研才有出路', '材料制备与性能研究', 5, 60000),
        ('生物科学', '理学', 4, 7, '本科就业极难，读研读博是常态', '生命科学研究', 4, 55000),
        ('环境工程', '工学', 4, 5, '就业面窄，考公务员是主要出路', '环境污染治理', 6, 55000),
    ]
    conn = get_conn()
    conn.executemany(
        """INSERT OR IGNORE INTO major (name,category,degree_years,degree_binding,degree_binding_note,description,ai_replace_risk,avg_salary)
           VALUES (?,?,?,?,?,?,?,?)""",
        seed_majors
    )

    seed_batch_lines = [
        (2023, '理科', '本科一批', 514),
        (2023, '理科', '本科二批', 409),
        (2023, '理科', '专科批', 185),
        (2023, '文科', '本科一批', 547),
        (2023, '文科', '本科二批', 465),
        (2023, '文科', '专科批', 185),
        (2024, '理科', '本科一批', 511),
        (2024, '理科', '本科二批', 396),
        (2024, '理科', '专科批', 185),
        (2024, '文科', '本科一批', 521),
        (2024, '文科', '本科二批', 428),
        (2024, '文科', '专科批', 185),
        (2025, '物理类', '特招线', 535),
        (2025, '物理类', '本科线', 427),
        (2025, '物理类', '专科线', 185),
        (2025, '历史类', '特招线', 552),
        (2025, '历史类', '本科线', 471),
        (2025, '历史类', '专科线', 185),
    ]
    conn.executemany(
        "INSERT INTO batch_line (year,category,batch,score) VALUES (?,?,?,?)",
        seed_batch_lines
    )
    conn.commit()
    conn.close()

    # Always enforce correct 2025 batch lines (corrects any stale data from old builds)
    _fix_2025_batch_lines()


def _fix_2025_batch_lines() -> None:
    """Ensure 2025 batch lines are always correct, even in pre-existing databases."""
    correct_lines = [
        (2025, '物理类', '特招线', 535),
        (2025, '物理类', '本科线', 427),
        (2025, '物理类', '专科线', 185),
        (2025, '历史类', '特招线', 552),
        (2025, '历史类', '本科线', 471),
        (2025, '历史类', '专科线', 185),
    ]
    conn = get_conn()
    conn.execute("DELETE FROM batch_line WHERE year=2025")
    conn.executemany(
        "INSERT INTO batch_line (year,category,batch,score) VALUES (?,?,?,?)",
        correct_lines
    )
    conn.commit()
    conn.close()
