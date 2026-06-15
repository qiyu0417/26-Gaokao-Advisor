"""Zhang Xuefeng style advisory engine (rule-based, offline)."""
import json
import os
import random
from typing import Optional
from dataclasses import dataclass, field
from app.data.models import StudentProfile
from app.data.database import get_conn, get_rules_dir


def _load_json(filename: str) -> dict:
    path = os.path.join(get_rules_dir(), filename)
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


@dataclass
class DialogueState:
    """Tracks a conversation session."""
    profile: StudentProfile
    history: list = field(default_factory=list)
    round: int = 0
    triggered_models: set = field(default_factory=set)
    triggered_heuristics: set = field(default_factory=set)


class AdvisorEngine:
    """Zhang Xuefeng style advisory engine."""

    def __init__(self):
        self._mental_models = _load_json('mental_models.json')
        self._heuristics = _load_json('heuristics.json')
        self._quotes = _load_json('golden_quotes.json')['quotes']

    def start_dialogue(self, profile: StudentProfile) -> DialogueState:
        """Begin a new advisory session."""
        state = DialogueState(profile=profile)
        greeting = self._generate_greeting(profile)
        state.history.append({"role": "advisor", "content": greeting})
        state.round = 0
        return state

    def respond(self, state: DialogueState, user_message: str) -> str:
        """Generate next response based on user input."""
        state.history.append({"role": "user", "content": user_message})
        state.round += 1

        responses: list[str] = []
        msg_lower = user_message.lower()

        for _model_name, _model_data in self._mental_models.items():
            keywords = _model_data.get('trigger_keywords', [])
            if any(kw in user_message for kw in keywords):
                # Trigger general analysis via model logic
                pass

        # Soul questioning (rounds 1-3)
        if state.round <= 3:
            resp = self._execute_soul_question(state, user_message)
            if resp:
                responses.append(resp)
                state.triggered_heuristics.add('灵魂追问法')

        if not responses:
            responses.append(self._general_analysis(state))

        # Progressive analysis layers
        if state.round >= 3 and '城市优先原则' not in state.triggered_heuristics:
            state.triggered_heuristics.add('城市优先原则')
            responses.append(self._execute_city_priority(state))

        if state.round >= 5 and '不可替代性检验' not in state.triggered_heuristics:
            state.triggered_heuristics.add('不可替代性检验')
            responses.append(self._execute_ai_risk(state))

        if state.round >= 7 and '10年后压迫测试' not in state.triggered_heuristics:
            state.triggered_heuristics.add('10年后压迫测试')
            responses.append(self._execute_ten_year_test(state))

        combined = '\n\n'.join(responses)
        state.history.append({"role": "advisor", "content": combined})
        return combined

    def close_dialogue(self, state: DialogueState) -> str:
        """End the session with a golden quote."""
        quote = random.choice(self._quotes)
        close_msg = f"行，咱最后说一句：\n\n「{quote['text']}」\n\n你自己好好琢磨琢磨。有啥想问的随时再来。"
        state.history.append({"role": "advisor", "content": close_msg})
        return close_msg

    def _generate_greeting(self, profile: StudentProfile) -> str:
        cat = profile.category
        score = profile.score
        rank = profile.rank
        conn = get_conn()
        batch_rows = conn.execute(
            "SELECT batch, score FROM batch_line WHERE year=2025 AND category=? ORDER BY score DESC",
            (cat,)
        ).fetchall()
        conn.close()
        batch_info = '、'.join(f"{r['batch']}{r['score']}分" for r in batch_rows)
        return (
            f"你好！咱先看下你的情况：{cat}{score}分，位次{rank}名。\n"
            f"2025河南{cat}各批次线：{batch_info}。\n\n"
            f"跟我说说你的想法：想去哪个城市？对什么专业感兴趣？家里条件咋样？我帮你捋捋。"
        )

    def _execute_soul_question(self, state: DialogueState, msg: str) -> Optional[str]:
        triggers = self._heuristics.get('灵魂追问法', {}).get('triggers', {})
        for keyword, questions in triggers.items():
            if keyword in msg:
                idx = min(state.round - 1, len(questions) - 1)
                return questions[max(0, idx)]
        return None

    def _execute_city_priority(self, state: DialogueState) -> str:
        p = state.profile
        if p.preferred_majors:
            major = p.preferred_majors[0]
            return (
                f"还有个事你得注意。咱河南是人口大省，但高端产业确实没沿海多。"
                f"学{major}的话，我建议往东走，往南走。你留在河南，对口企业少，实习都难找。"
            )
        return ("选城市这个事，我跟你说，比你选学校还重要。你大学四年在那个城市，"
                "你的人脉、见识、实习机会全在那儿。毕业了你大概率也就留那了。")

    def _execute_ai_risk(self, state: DialogueState) -> str:
        return (
            "咱再聊一个你可能没想过的事：AI替代。你现在18岁，你想想10年后你28岁的时候，"
            "你学的这个专业还存在不存在？我建议你选那些机器干不了的：需要跟人打交道的、"
            "需要创意的、需要复杂判断的。翻译、基础编程、基础会计这些东西，AI已经在干了。"
        )

    def _execute_ten_year_test(self, state: DialogueState) -> str:
        return (
            "最后你问自己一个问题：10年后的你，想过什么样的生活？"
            "是坐在写字楼里敲代码，还是站在讲台上教书，还是穿着白大褂查房？"
            "想清楚了再选专业，别到时候再后悔。换专业的成本，比你想象的高得多。"
        )

    def _general_analysis(self, state: DialogueState) -> str:
        p = state.profile
        conn = get_conn()
        rows = conn.execute(
            "SELECT batch, score FROM batch_line WHERE year=2025 AND category=? ORDER BY score DESC",
            (p.category,)
        ).fetchall()
        conn.close()

        max_batch = rows[0] if rows else None
        if max_batch and p.score >= max_batch['score']:
            level = f"你过了{max_batch['batch']}线，一本没问题。"
        elif len(rows) > 1 and p.score >= rows[1]['score']:
            level = f"你在{rows[1]['batch']}线上，二本有把握。"
        else:
            level = "你这个分数，咱得务实一点。"

        return (
            f"{level}\n"
            f"你现在这个位次，在河南大概能上什么学校呢？我建议你先想想以后想干啥，"
            f"咱从就业倒推回来选学校和专业。你有想过毕业后想做什么吗？"
        )
