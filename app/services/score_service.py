"""Score and rank calculation service."""
from typing import Optional
from app.data.database import get_conn


def score_to_rank(score: int, year: int, category: str) -> Optional[int]:
    """Convert a score to its cumulative rank using 一分一段表."""
    conn = get_conn()
    row = conn.execute(
        "SELECT rank FROM score_segment WHERE year=? AND category=? AND score=?",
        (year, category, score)
    ).fetchone()
    if row:
        conn.close()
        return row['rank']
    above = conn.execute(
        "SELECT score, rank FROM score_segment WHERE year=? AND category=? AND score > ? ORDER BY score ASC LIMIT 1",
        (year, category, score)
    ).fetchone()
    below = conn.execute(
        "SELECT score, rank FROM score_segment WHERE year=? AND category=? AND score < ? ORDER BY score DESC LIMIT 1",
        (year, category, score)
    ).fetchone()
    conn.close()
    if above and below:
        fraction = (score - below['score']) / (above['score'] - below['score'])
        rank = int(below['rank'] - fraction * (below['rank'] - above['rank']))
        return max(1, rank)
    return None


def rank_to_score(rank: int, year: int, category: str) -> Optional[int]:
    """Find the score corresponding to a given rank in a given year."""
    conn = get_conn()
    row = conn.execute(
        "SELECT score FROM score_segment WHERE year=? AND category=? AND rank >= ? ORDER BY rank ASC LIMIT 1",
        (year, category, rank)
    ).fetchone()
    conn.close()
    return row['score'] if row else None


def get_equivalent_scores(score: int, from_year: int, to_years: list[int], category: str) -> dict:
    """Calculate equivalent scores across years using rank as anchor."""
    rank = score_to_rank(score, from_year, category)
    if rank is None:
        return {}
    result = {'rank': rank, f'{from_year}_score': score}
    for y in to_years:
        eq_score = rank_to_score(rank, y, category)
        if eq_score is not None:
            result[f'{y}_score'] = eq_score
            result[f'{y}_rank'] = rank
    return result


def get_batch_lines(year: int, category: str) -> list[dict]:
    """Get all batch lines for a year/category."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT batch, score FROM batch_line WHERE year=? AND category=? ORDER BY score DESC",
        (year, category)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_rank_distribution(year: int, category: str, score_range: tuple[int, int]) -> list[dict]:
    """Get score-rank data for a range (for charts)."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT score, rank FROM score_segment WHERE year=? AND category=? AND score BETWEEN ? AND ? ORDER BY score DESC",
        (year, category, score_range[0], score_range[1])
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
