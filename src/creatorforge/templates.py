"""Voice and style templates for Creator Forge.

Used by the engagement pipeline to generate reply drafts
in Daniel's authentic voice — non-technical, educator-focused,
Bitcoin + AI specialist.
"""

from dataclasses import dataclass


@dataclass
class VoiceTemplate:
    """A reply style template."""
    id: str
    name: str
    description: str
    tone: str
    openings: list[str]
    closings: list[str]
    example: str


TEMPLATES: list[VoiceTemplate] = [
    VoiceTemplate(
        id="educator",
        name="Educator (Default)",
        description="Affirm the point, then add a specific, actionable insight. Show you've built/tried things in this space.",
        tone="Warm, generous with knowledge, non-jargony",
        openings=[
            "Exactly — I learned this building my first agent.",
            "This is spot on. The thing most people miss is…",
            "100%. Here's what made this click for me:",
            "Great point. One thing I'd add from actually building this:",
        ],
        closings=[
            "That's the pattern I keep seeing in production.",
            "This changed how I think about it.",
            "Happy to share more if useful.",
        ],
        example="Exactly — I learned this the hard way when building my first agent. The key insight is that tool selection matters less than pipeline design. I now spend 80% of my time on the glue between tools, not the tools themselves.",
    ),
    VoiceTemplate(
        id="challenge",
        name="Thoughtful Challenge",
        description="Surface an edge case or assumption worth probing. Curious, not confrontational.",
        tone="Respectful skepticism, systems thinking",
        openings=[
            "Does this hold when…",
            "Curious — have you seen this work at scale?",
            "One thing I wonder about:",
            "What about the edge case where…",
        ],
        closings=[
            "Would love to hear if you've tested that.",
            "Maybe I'm missing something though.",
            "Curious what you think.",
        ],
        example="Does this hold at scale? I've found that pipelines that work for 5 creators break at 50 — the failure mode isn't the tools, it's the handoffs between them.",
    ),
    VoiceTemplate(
        id="question",
        name="Engagement Question",
        description="Soft follow-up that invites a response. Natural, not salesy.",
        tone="Genuine curiosity, peer-to-peer",
        openings=[
            "What's your biggest hurdle with…",
            "How are you thinking about…",
            "Have you tried…",
            "What made you decide to…",
        ],
        closings=[
            "Curious how you approach it.",
            "Always looking to learn from others doing this.",
        ],
        example="What's your biggest hurdle with content repurposing? I've found the transcript→clip step is where most people give up.",
    ),
    VoiceTemplate(
        id="agree",
        name="Agreement + Insight",
        description="Validate the core point, then extend it with a unique angle.",
        tone="Collaborative, generous, specific",
        openings=[
            "This. And here's the pattern I see:",
            "Couldn't agree more. The second-order effect is…",
            "Nailed it. What's underappreciated is…",
        ],
        closings=[
            "That's the real opportunity.",
            "This distinction changes everything.",
        ],
        example="This. And here's the pattern I see: creators who systematize their workflow ship 5x more than those who rely on inspiration. The tools don't create consistency — pipelines do.",
    ),
]


def get_template(template_id: str) -> VoiceTemplate | None:
    """Get a voice template by ID."""
    for t in TEMPLATES:
        if t.id == template_id:
            return t
    return None


def list_templates() -> list[VoiceTemplate]:
    """Return all voice templates."""
    return TEMPLATES
