#!/usr/bin/env python3
"""
一次性初始化 3 天起步练习包（2 篇商业/职场 + 1 篇科技/生活），并自动构建 audio.mp3 与 data/packs.js。
"""

import asyncio
import json
from pathlib import Path

from build_pack import build_tts_pack
import build_data

ROOT = Path(__file__).resolve().parent.parent
PACKS_DIR = ROOT / "packs"

STARTER_SPECS = [
    {
        "id": "2026-12-24-audit-meeting",
        "date": "2026-12-24",
        "title": "Flagging a Revenue Cutoff Discrepancy",
        "subtitle": "职场碰头会 · 向审计经理快速汇报年终收入截止性异常",
        "category": "商业/职场",
        "accent": "美音双人",
        "source_type": "保底精听包（双人职场对话）",
        "pause_sec": 0.42,
        "rate": "+0%",
        "context": "年终审计外勤期间，Senior 向 Manager 汇报在检查 12 月最后一周发货单时发现的提前确认收入线索。重点练习职场简洁汇报与自然衔接词。",
        "key_expressions": [
            {
                "phrase": "flag an issue",
                "meaning": "标出/提醒注意一个问题",
                "example": "I wanted to flag a potential cutoff issue before we sign off."
            },
            {
                "phrase": "jump straight to the bottom line",
                "meaning": "直奔核心结论",
                "example": "Given the time constraint, let me jump straight to the bottom line."
            },
            {
                "phrase": "something looks off with...",
                "meaning": "……看起来有点不对劲（地道口语）",
                "example": "Something looked off with three large shipments booked on December 30th."
            },
            {
                "phrase": "walk me through...",
                "meaning": "带我过一遍……",
                "example": "Can you walk me through the supporting documents you pulled?"
            }
        ],
        "speaking_prompts": [
            {
                "question": "Imagine you are the auditor. In 45–60 seconds, explain what discrepancy you found and what next step you propose.",
                "hint": "试着用上：flag an issue / something looked off / walk you through / follow up with the client。"
            },
            {
                "question": "Have you ever spotted a mistake in a group project or data sheet? How did you bring it up?",
                "hint": "按「背景 → 怎么发现的 → 怎么沟通解决」三句话讲清，不追求复杂长难句。"
            }
        ],
        "lines": [
            {
                "speaker": "Ava",
                "role": "Auditor",
                "en": "Hey Andrew, do you have two minutes? I wanted to flag a potential revenue cutoff issue before we wrap up fieldwork.",
                "zh": "嗨 Andrew，你现在有两分钟吗？在结束外勤前，我想先提一个潜在的收入截止性问题。",
                "linking": "wanted to → wanna / wrap up → wra-pup",
                "vocab": ["flag an issue", "cutoff", "wrap up", "fieldwork"]
            },
            {
                "speaker": "Andrew",
                "role": "Manager",
                "en": "Sure, go ahead. Give me the bottom line first—how big is the exposure?",
                "zh": "可以，你说吧。先说核心结论——涉及金额有多大？",
                "linking": "go ahead → go-wahead / bottom line",
                "vocab": ["bottom line", "exposure"]
            },
            {
                "speaker": "Ava",
                "role": "Auditor",
                "en": "It's roughly two point four million dollars across three shipments booked on December thirtieth.",
                "zh": "大概 240 万美元，分布在 12 月 30 日入账的三笔发货里。",
                "linking": "roughly two point four / booked on → book-ton",
                "vocab": ["roughly", "booked on"]
            },
            {
                "speaker": "Ava",
                "role": "Auditor",
                "en": "Something looked off when I matched the invoices against the warehouse dispatch logs.",
                "zh": "我把发票和仓库发运台账核对时，发现有点不对劲。",
                "linking": "looked off → look-toff / matched the → match-the",
                "vocab": ["look off", "dispatch logs"]
            },
            {
                "speaker": "Andrew",
                "role": "Manager",
                "en": "Got it. Did the goods actually leave the warehouse before midnight on the thirty-first?",
                "zh": "明白了。那货物在 31 号零点前到底有没有真正出库？",
                "linking": "Got it → Go-dit / leave the",
                "vocab": ["Got it", "before midnight"]
            },
            {
                "speaker": "Ava",
                "role": "Auditor",
                "en": "Not according to the carrier receipts. The trucking company didn't pick them up until January second.",
                "zh": "按承运商回单来看并没有。物流公司直到 1 月 2 号才来提货。",
                "linking": "according to → accordin-to / pick them up → pick-em-up",
                "vocab": ["carrier receipts", "pick up"]
            },
            {
                "speaker": "Andrew",
                "role": "Manager",
                "en": "Good catch. Let's pull the shipping terms to check when control transfers, and then I'll loop in the controller.",
                "zh": "抓得好。我们把发运条款调出来确认控制权转移时点，然后我把财务总监拉进沟通。",
                "linking": "Good catch / pull the / loop in → loo-pin",
                "vocab": ["Good catch", "control transfers", "loop in"]
            },
            {
                "speaker": "Ava",
                "role": "Auditor",
                "en": "Sounds like a plan. I'll send over a quick summary table right after this.",
                "zh": "就这么办。我回头马上发你一份简明汇总表。",
                "linking": "Sounds like a → Sound-sli-ka / send over → sen-dover",
                "vocab": ["Sounds like a plan", "send over"]
            }
        ]
    },
    {
        "id": "2026-12-25-ai-workflow",
        "date": "2026-12-25",
        "title": "Why 'Good Enough' Habits Beat Perfect Systems",
        "subtitle": "科技与效率播客 · 为什么轻量可持续的习惯胜过完美计划",
        "category": "科技/生活",
        "accent": "美音播客",
        "source_type": "保底精听包（单人播客独白）",
        "pause_sec": 0.42,
        "rate": "+0%",
        "context": "一档轻松的个人成长与效率播客片段，讨论为什么大多数人设定了宏大计划却在两周内放弃，以及如何用「低摩擦闭环」坚持下来。适合练习观点陈述与举例过渡。",
        "key_expressions": [
            {
                "phrase": "fall off the wagon",
                "meaning": "半途而废、中断原本的习惯",
                "example": "Most people build an elaborate routine and fall off the wagon within ten days."
            },
            {
                "phrase": "take the grunt work off your plate",
                "meaning": "把繁琐重复的杂活从你手里接过去",
                "example": "A simple tool can take the repetitive grunt work off your plate."
            },
            {
                "phrase": "lower the friction",
                "meaning": "降低启动阻力/摩擦力",
                "example": "The secret isn't willpower—it's lowering the friction to start."
            },
            {
                "phrase": "compound over time",
                "meaning": "随时间产生复利效应",
                "example": "Twenty messy minutes every day will compound faster than a rare three-hour sprint."
            }
        ],
        "speaking_prompts": [
            {
                "question": "Do you agree that lowering friction matters more than willpower? Share one habit you want to build this year.",
                "hint": "结构：表态（I couldn't agree more / Honestly...）+ 自己的一个例子 + 打算怎么降低阻力。"
            },
            {
                "question": "How do you currently use AI tools to take repetitive work off your plate?",
                "hint": "尽量用具体动词：summarize, draft, organize, double-check。"
            }
        ],
        "lines": [
            {
                "speaker": "Brian",
                "role": "Host",
                "en": "Every January, we spend hours designing the ultimate productivity system, only to abandon it by mid-February.",
                "zh": "每年一月，我们都会花好几个小时设计终极效率系统，结果二月中旬就彻底弃坑了。",
                "linking": "spend hours → spen-dours / abandon it → abando-nit",
                "vocab": ["ultimate", "abandon"]
            },
            {
                "speaker": "Brian",
                "role": "Host",
                "en": "The problem usually isn't a lack of motivation. It's that our daily bar is simply set too high.",
                "zh": "问题通常不在于缺乏动力，而在于我们把每天的起步门槛设得太高了。",
                "linking": "lack of → la-kof / set too high → se-too-high",
                "vocab": ["daily bar", "set too high"]
            },
            {
                "speaker": "Brian",
                "role": "Host",
                "en": "When a habit requires an hour of uninterrupted focus, one busy Tuesday is enough to make you fall off the wagon.",
                "zh": "当一个习惯需要整整一小时不受打扰的专注时，只要赶上一个忙碌的周二，就足以让你断档。",
                "linking": "an hour of → a-nou-rof / fall off → fal-loff",
                "vocab": ["uninterrupted", "fall off the wagon"]
            },
            {
                "speaker": "Brian",
                "role": "Host",
                "en": "That's why I've switched to what I call a 'minimum viable routine'—something I can still finish on my worst days.",
                "zh": "所以我现在改成了我称之为「最小可行日常」的做法——哪怕在状态最差的日子里也能做完。",
                "linking": "what I call → wha-dai-call / worst days → wors-days",
                "vocab": ["minimum viable", "on my worst days"]
            },
            {
                "speaker": "Brian",
                "role": "Host",
                "en": "And here's where modern tools actually shine: they take the repetitive grunt work off your plate.",
                "zh": "而现代工具真正发光的地方就在这里：它们能把重复繁琐的准备工作从你手里接过去。",
                "linking": "here's where / off your plate → of-your-plate",
                "vocab": ["grunt work", "off your plate"]
            },
            {
                "speaker": "Brian",
                "role": "Host",
                "en": "If your materials are already queued up and ready to go, you don't waste ten minutes deciding where to start.",
                "zh": "如果你的材料已经排好队随时可用，你就不会白白浪费十分钟去纠结从哪开始。",
                "linking": "queued up → queue-dup / ready to go",
                "vocab": ["queued up", "ready to go"]
            },
            {
                "speaker": "Brian",
                "role": "Host",
                "en": "Lower the friction, show up for twenty minutes, and let consistency compound over time.",
                "zh": "降低启动阻力，每天露面二十分钟，让坚持在时间里产生复利。",
                "linking": "show up for → sho-wup-for / compound over → compoun-dover",
                "vocab": ["lower the friction", "show up", "compound"]
            }
        ]
    },
    {
        "id": "2026-12-26-case-interview",
        "date": "2026-12-26",
        "title": "Handling a Tough Behavioral Interview Question",
        "subtitle": "英文求职面试 · 如何得体回答「与客户/队友意见分歧」",
        "category": "商业/职场",
        "accent": "英美混搭",
        "source_type": "保底精听包（双人面试模拟）",
        "pause_sec": 0.45,
        "rate": "+0%",
        "context": "四大/咨询英文行为面试经典题：面试官（英音）追问候选人（美音）一次顶住压力坚持专业判断的经历。重点学习如何在开口前争取思考时间，以及用 STAR 结构自然串联。",
        "key_expressions": [
            {
                "phrase": "push back on...",
                "meaning": "对……提出反对意见/顶住压力据理力争",
                "example": "Tell me about a time you had to push back on a client."
            },
            {
                "phrase": "structure my thoughts for a second",
                "meaning": "花一秒钟理顺思路（极其自然的缓冲句）",
                "example": "That's a great question—let me structure my thoughts for a second."
            },
            {
                "phrase": "walk through the rationale",
                "meaning": "讲清楚背后的逻辑与依据",
                "example": "Instead of arguing, I walked them through the underlying rationale."
            },
            {
                "phrase": "meet halfway / reach alignment",
                "meaning": "达成共识/找到折中方案",
                "example": "Once they saw the numbers, we reached alignment pretty quickly."
            }
        ],
        "speaking_prompts": [
            {
                "question": "Now it's your turn: Tell me about a time you disagreed with a teammate or supervisor. What did you do?",
                "hint": "先用缓冲句开场，再按 S/T(1句) → A(2句具体动作) → R(1句结果) 控制在 60 秒内。"
            },
            {
                "question": "Practice saying the opening transition smoothly 3 times without pausing awkwardly.",
                "hint": "“That's a great question—let me structure my thoughts for a second. One situation that comes to mind is...”"
            }
        ],
        "lines": [
            {
                "speaker": "Sonia",
                "role": "Interviewer",
                "en": "Thanks for walking me through your internship. Now, could you tell me about a time you had to push back on a client or a senior teammate?",
                "zh": "谢谢你带我过了一遍实习经历。接下来，能分享一次你不得不对客户或资深队友提出反对意见的经历吗？",
                "linking": "walking me through / push back on → push-ba-kon",
                "vocab": ["push back on", "senior teammate"]
            },
            {
                "speaker": "Andrew",
                "role": "Candidate",
                "en": "That's a great question—let me structure my thoughts for a second. One situation that comes to mind is from my summer audit internship.",
                "zh": "这是个很好的问题——容我花一秒理一下思路。我立刻想到的一个场景是去年暑期审计实习。",
                "linking": "structure my thoughts / comes to mind → come-sto-mind",
                "vocab": ["structure my thoughts", "comes to mind"]
            },
            {
                "speaker": "Andrew",
                "role": "Candidate",
                "en": "The client's finance team wanted to classify a long-term software customization fee as an immediate one-off expense.",
                "zh": "客户的财务团队想把一笔长期软件定制费直接确认为当期一次性费用。",
                "linking": "wanted to → wanna / one-off → wa-noff",
                "vocab": ["classify", "one-off expense"]
            },
            {
                "speaker": "Andrew",
                "role": "Candidate",
                "en": "On paper, their argument sounded convenient, but the contract terms clearly showed multi-year deliverables.",
                "zh": "表面上看他们的理由很省事，但合同条款明确显示这是跨年度交付的。",
                "linking": "On paper / sounded convenient",
                "vocab": ["On paper", "deliverables"]
            },
            {
                "speaker": "Sonia",
                "role": "Interviewer",
                "en": "And how did you handle that without making the conversation defensive?",
                "zh": "那你是怎么处理这件事，同时不让对话陷入防御对立的？",
                "linking": "how did you → how-dju / without making",
                "vocab": ["defensive"]
            },
            {
                "speaker": "Andrew",
                "role": "Candidate",
                "en": "Instead of saying they were wrong, I prepared a side-by-side comparison of the contract clauses and the accounting standard.",
                "zh": "我没有直接说他们错了，而是做了一份合同条款与会计准则的并列对照表。",
                "linking": "Instead of → Instea-dof / side-by-side",
                "vocab": ["side-by-side comparison", "clauses"]
            },
            {
                "speaker": "Andrew",
                "role": "Candidate",
                "en": "I walked them through the rationale step by step, and once they saw the impact on next year's margin, we reached alignment quickly.",
                "zh": "我一步步带他们过了背后的逻辑，他们一看到对明年利润率的影响，我们很快就达成了共识。",
                "linking": "step by step / reached alignment → reach-talignment",
                "vocab": ["rationale", "reach alignment"]
            },
            {
                "speaker": "Sonia",
                "role": "Interviewer",
                "en": "That's a very grounded approach—leading with evidence always takes the emotion out of a tough conversation.",
                "zh": "这是非常扎实的处理方式——用证据开路总能把棘手对话里的情绪剥离出去。",
                "linking": "takes the emotion out → takes-the-emotion-out",
                "vocab": ["grounded", "lead with evidence"]
            }
        ]
    }
]


async def main() -> None:
    for spec in STARTER_SPECS:
        pack_dir = PACKS_DIR / spec["id"]
        pack_dir.mkdir(parents=True, exist_ok=True)
        spec_path = pack_dir / "spec.json"
        spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        await build_tts_pack(spec_path)
    build_data.main()


if __name__ == "__main__":
    asyncio.run(main())
