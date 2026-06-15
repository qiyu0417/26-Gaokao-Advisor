"""College recommendation engine (冲稳保策略)."""
from dataclasses import dataclass
from app.data.database import get_conn
from app.data.models import StudentProfile


@dataclass(frozen=True)
class Recommendation:
    school_name: str
    major_name: str
    category: str
    safety_margin: float
    school_level: str
    city: str
    last_year_score: int
    last_year_rank: int
    degree_binding: int
    degree_binding_note: str
    reason: str


CITY_TIER = {
    '北京': 10, '上海': 10, '深圳': 10, '广州': 9,
    '杭州': 8, '南京': 8, '武汉': 8, '成都': 8, '西安': 7, '长沙': 7,
    '郑州': 6, '青岛': 7, '大连': 7, '厦门': 7, '重庆': 7, '天津': 7, '苏州': 8,
    '合肥': 6, '济南': 6, '沈阳': 6, '哈尔滨': 6, '长春': 6, '福州': 6,
    '南昌': 5, '南宁': 5, '昆明': 5, '贵阳': 5, '太原': 5,
    '兰州': 4, '乌鲁木齐': 4, '拉萨': 3, '西宁': 4, '银川': 4,
}

SCHOOL_LEVEL_SCORE = {'985': 10, '211': 7, '双一流': 6, '普通': 3}


def _city_score(city: str) -> int:
    for k, v in CITY_TIER.items():
        if k in city:
            return v
    return 3


def _calculate_score(school_name: str, school_level: str, city: str,
                     major_binding: int, avg_salary: int, safety_margin: float,
                     preferred_cities: tuple[str, ...], preferred_majors: tuple[str, ...],
                     preferred_levels: tuple[str, ...]) -> float:
    school_match = SCHOOL_LEVEL_SCORE.get(school_level, 3)
    if preferred_levels and school_level in preferred_levels:
        school_match += 3
    school_match = school_match + max(0, safety_margin / 5)

    major_match = 5.0
    if avg_salary:
        major_match += min(avg_salary / 30000, 3)

    city_match = _city_score(city) / 2.0
    if preferred_cities and any(c in city for c in preferred_cities):
        city_match += 3

    job_prospect = 5.0 - (major_binding / 3.0)
    return school_match * 0.4 + major_match * 0.3 + city_match * 0.2 + job_prospect * 0.1


def get_recommendations(profile: StudentProfile, limit: int = 30) -> list[Recommendation]:
    """Generate 冲稳保 recommendations for a student profile."""
    rank = profile.rank
    category = profile.category
    conn = get_conn()

    rows = conn.execute("""
        SELECT sm.min_score, sm.min_rank, sm.enrollment_count,
               s.name as school_name, s.level, s.city,
               m.name as major_name, m.degree_binding, m.degree_binding_note, m.avg_salary
        FROM school_major sm
        JOIN school s ON sm.school_id = s.id
        JOIN major m ON sm.major_id = m.id
        WHERE sm.year = 2025 AND sm.min_rank > 0
        ORDER BY sm.min_rank ASC
    """).fetchall()

    results: list[Recommendation] = []
    for row in rows:
        min_rank_val = row['min_rank']
        if min_rank_val == 0:
            continue
        safety_margin = (rank - min_rank_val) / min_rank_val * 100

        if safety_margin < -15:
            continue
        elif safety_margin < 0:
            tier = '冲'
        elif safety_margin <= 15:
            tier = '稳'
        elif safety_margin <= 40:
            tier = '保'
        else:
            continue

        score = _calculate_score(
            school_name=row['school_name'], school_level=row['level'],
            city=row['city'], major_binding=row['degree_binding'],
            avg_salary=row['avg_salary'] or 0, safety_margin=safety_margin,
            preferred_cities=profile.preferred_cities,
            preferred_majors=profile.preferred_majors,
            preferred_levels=profile.preferred_levels,
        )

        reason_parts = []
        if safety_margin < 0:
            reason_parts.append(f"去年最低位次{min_rank_val}，你差{abs(safety_margin):.0f}%，可以冲一冲")
        elif safety_margin <= 15:
            reason_parts.append(f"去年最低位次{min_rank_val}，你的位次刚好匹配")
        else:
            reason_parts.append(f"去年最低位次{min_rank_val}，你的位次超出{safety_margin:.0f}%，稳上")

        if row['degree_binding'] >= 7 and '双一流' not in row['level'] and row['level'] not in ('985', '211'):
            reason_parts.append(f"⚠ {row['major_name']}学历绑定高，{row['level']}需慎重")

        results.append(Recommendation(
            school_name=row['school_name'],
            major_name=row['major_name'],
            category=tier,
            safety_margin=round(safety_margin, 1),
            school_level=row['level'],
            city=row['city'],
            last_year_score=row['min_score'],
            last_year_rank=row['min_rank'],
            degree_binding=row['degree_binding'],
            degree_binding_note=row['degree_binding_note'],
            reason='。'.join(reason_parts),
        ))

    conn.close()

    # Distribute evenly: take top N/3 from each category
    chong = [r for r in results if r.category == '冲']
    wen = [r for r in results if r.category == '稳']
    bao = [r for r in results if r.category == '保']

    chong.sort(key=lambda r: r.safety_margin, reverse=True)  # closest to achievable first
    wen.sort(key=lambda r: abs(r.safety_margin))  # closest to exact match first
    bao.sort(key=lambda r: r.safety_margin)  # safest first

    per_tier = max(limit // 3, 5)
    balanced = chong[:per_tier] + wen[:per_tier] + bao[:per_tier]
    return balanced[:limit]
