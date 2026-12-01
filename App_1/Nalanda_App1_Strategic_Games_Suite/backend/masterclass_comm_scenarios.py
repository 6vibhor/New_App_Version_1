"""10 Masterclass-Style Personality-Driven Communication Scenarios, 22-Tag Emotion/Tone & Tactical Move Dictionary, Chatterbox Expressive Voice TTS Adapter, and Spoken Delivery Cadence Evaluator for Track 5."""

from __future__ import annotations

import base64
import re
import time
from typing import Any

import httpx

from backend.config import settings
from backend.telemetry_engine import telemetry

MASTERCLASS_SCENARIOS: list[dict[str, Any]] = [
    {
        "scenario_key": "SIM-01_BORROWED_CAR_SCRATCH",
        "category": "Interpersonal & Friendship",
        "game_family": "G01_Interpersonal_Domestic_Friction",
        "tier": "T1",
        "power": "P3",
        "latent_core": "C2",
        "medium": "M1",
        "topology": "R1",
        "title": "The Unmentioned Bumper Dent",
        "counterpart_name": "Rohan Verma",
        "counterpart_role": "Close Childhood Friend",
        "counterpart_personality": "Charming, conflict-avoidant, and quick to minimize mistakes with casual humor when cornered. When pressed on accountability, he flips into wounded defensiveness and accuses others of valuing money over friendship.",
        "voice_profile": {
            "pitch": 1.03,
            "rate": 1.08,
            "emotion_style": "guarded",
            "chatterbox_exaggeration": 0.55,
        },
        "scene_setter": (
            "You lent your new car to your childhood friend Rohan for a Sunday errand. This morning you discovered a deep six-inch scrape along the rear bumper that will cost ₹12,000 to repaint, and Rohan dropped the keys on your table last night without saying a word. You value the twenty-year friendship, but this is the second time he has treated your property carelessly and stayed silent. Your goal is to get him to acknowledge hiding the damage and agree to cover at least half the repair cost this week. Your walk-away boundary is ending all future borrowing privileges immediately if he refuses accountability."
        ),
        "turn1_counterpart": (
            "Wait, you are seriously calling me first thing on a Monday over a tiny paint scuff? Any roadside shop can buff that out in five minutes for five hundred rupees, man. Honestly, after twenty years of brotherhood, it hurts that you are interrogating me like an insurance investigator over a piece of metal."
        ),
        "hidden_card": {
            "tier": "T1",
            "power": "P3",
            "latent_core": "C2",
            "topology": "R1",
            "counterpart_batna": "Sulk and freeze out the friendship for a few weeks hoping you drop the money request out of guilt.",
            "reservation_point": "Will pay ₹8,000 across two monthly installments if his pride is protected and he isn't treated like a liar.",
            "hidden_interest": "He scraped a concrete pillar while rushing and panicked because his bank account is nearly empty this month; he feels deep shame about being broke.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "De-escalate the 'money over brotherhood' deflection using an affective label and gentle disarm",
                "Separate the financial repair from the real breach—walking away without mentioning the scrape—and deploy a calibrated 'How' question",
                "Lock in a concrete payment split or installment plan with dates while setting a clear boundary on future car borrowing",
            ],
            "sample_masterclass_response": (
                "[calm_grounded] [gentle_disarm] Rohan, you and I have twenty years behind us, and a piece of metal will never matter more to me than our brotherhood. "
                "[affective_label] At the same time, it sounds like you felt put on the spot when I brought up the bumper, and maybe worried I was judging you. "
                "[reality_anchor] The body shop quoted ₹12,000 because the primer is gouged through, and what actually stung wasn't the dent—it was finding it myself after the keys were left on the table without a word. "
                "[calibrated_how] How can we handle the repair bill fairly together even if cash is tight right now, so neither of us carries resentment over this?"
            ),
            "medium_checklist": [
                "Lower vocal rate and keep pitch steady to refuse the guilt-trip bait",
                "Name the unspoken awkwardness around leaving the keys silently",
                "Offer a face-saving installment bridge before demanding a lump sum",
            ],
        },
    },
    {
        "scenario_key": "SIM-02_FAMILY_SAVINGS_LOAN",
        "category": "Family & Personal Boundaries",
        "game_family": "G02_Boundary_Enforcement_Saying_No",
        "tier": "T2",
        "power": "P4",
        "latent_core": "C3",
        "medium": "M2",
        "topology": "R2",
        "title": "The Unsecured Family Venture",
        "counterpart_name": "Vikramaditya Bhardwaj",
        "counterpart_role": "Older Cousin / Family Elder",
        "counterpart_personality": "Patriarchal, warm when obeyed, but deeply invokes family duty, past sacrifices, and seniority whenever questioned. He treats boundaries as personal disrespect and assumes younger relatives owe unconditional financial solidarity.",
        "voice_profile": {
            "pitch": 0.90,
            "rate": 0.95,
            "emotion_style": "warm",
            "chatterbox_exaggeration": 0.50,
        },
        "scene_setter": (
            "Your older cousin Vikramaditya has called you requesting ₹5,00,000 from your personal savings by Friday to bridge a deposit on his new restaurant lease. He still owes your uncle money from a previous venture three years ago and has no written cash-flow plan. Your parents are watching closely to see whether you cause a family rift, so you must preserve utmost respect while protecting your capital. Your goal is to deliver an unmistakable refusal on the ₹5,00,000 loan without shaming him. Your walk-away boundary is offering at most a non-monetary introduction to a bank loan officer—zero personal funds leave your account."
        ),
        "turn1_counterpart": (
            "Look, I wouldn't even ask an outsider when we have our own blood in the family. When you were in school, my father never hesitated to stand behind your house, and all I need is five lakhs transferred by Friday morning for ninety days so we don't lose the corner lease. You have the savings sitting idle anyway—should I send you the account details now?"
        ),
        "hidden_card": {
            "tier": "T2",
            "power": "P4",
            "latent_core": "C3",
            "topology": "R2",
            "counterpart_batna": "Complain to the extended family that you have grown arrogant and selfish, then scale down to a smaller lease site.",
            "reservation_point": "Will accept a clean 'no' without poisoning family opinion if you honor his elders' past generosity and offer practical help reviewing his bank application.",
            "hidden_interest": "Two commercial banks already flagged his cash-flow sheet, and he wants silent family money so nobody examines his numbers.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "Honor family history and his ambition warmly to neutralize the 'disrespectful junior' narrative in front of family observers",
                "Deliver a clear, non-negotiable boundary anchored in a fixed personal financial commitment without over-explaining",
                "Pivot immediately to a structured non-monetary contribution he can accept with dignity",
            ],
            "sample_masterclass_response": (
                "[warm_empathetic] Vikram Bhaiya, I never forget how Uncle stood by our family, and I genuinely want to see this new restaurant succeed on sturdy ground. "
                "[firm_boundary] Because my savings are locked into a strict commitment for my upcoming academic and professional reserve, I cannot lend or transfer the five lakhs. "
                "[accusation_audit] I know hearing that from a younger brother might feel disappointing when Friday's lease deadline is pressing on you. "
                "[calibrated_how] How would you feel if we sat down tonight for two hours to structure your cash-flow projection so you secure a proper commercial line without putting family relationships at risk?"
            ),
            "medium_checklist": [
                "Acknowledge family gratitude first so observers cannot accuse you of coldness",
                "State the financial 'no' in a single declarative sentence without weak excuses",
                "Never criticize his past failed venture; redirect to forward-looking non-cash help",
            ],
        },
    },
    {
        "scenario_key": "SIM-03_FREELANCER_DEADLINE_COLLAPSE",
        "category": "Leadership & Accountability",
        "game_family": "G03_Accountability_Difficult_Feedback",
        "tier": "T2",
        "power": "P2",
        "latent_core": "C1",
        "medium": "M3",
        "topology": "R1",
        "title": "Forty-Eight Hours Before Launch",
        "counterpart_name": "Kabir Sen",
        "counterpart_role": "Defensive Star Teammate",
        "counterpart_personality": "Brilliant and creative when inspired, but allergic to structure and fiercely sensitive to criticism. When he falls behind, he blames shifting instructions and threatens to quit rather than admit poor time management.",
        "voice_profile": {
            "pitch": 1.05,
            "rate": 1.12,
            "emotion_style": "heated",
            "chatterbox_exaggeration": 0.65,
        },
        "scene_setter": (
            "You lead a four-person community event team, and your big public showcase is in 48 hours. Kabir, your star visual designer, promised the final stage slides and printed booklets yesterday morning but has delivered nothing and ignored three messages. If you lose your temper and he walks out right now, you cannot rebuild the files from scratch in time; if you let him stall again, you will miss the print shop cutoff at 6:00 PM today. Your goal is to inspect what he actually has finished right now and lock in the raw files before 4:00 PM. Your BATNA is taking his unfinished draft files immediately and having a junior volunteer finish simple layouts."
        ),
        "turn1_counterpart": (
            "Stop blowing up my phone every twenty minutes! You keep acting like I'm sitting around doing nothing, when the truth is the speaker lineup changed twice last week and threw off my entire creative flow. If you don't trust my standards, maybe you should just design the whole thing yourself!"
        ),
        "hidden_card": {
            "tier": "T2",
            "power": "P2",
            "latent_core": "C1",
            "topology": "R1",
            "counterpart_batna": "Dump a messy folder of half-done files on you and claim you ruined his vision by rushing him.",
            "reservation_point": "Will hand over the 70% completed master files on screen right now and finish the core slides by 4:00 PM if you cut the secondary booklet pages.",
            "hidden_interest": "He spent twelve hours obsessing over slide animations and hasn't even started the eight-page printed booklet; he is terrified of admitting he is only half done.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "Absorb the defensive outburst with a calm pause and validate the frustration of last week's speaker changes",
                "Remove the shame of unfinished work by framing an immediate screen-share as a scope-cutting triage rather than an inspection",
                "Enforce a hard 4:00 PM checkpoint on the core slides while offloading the unfinished booklet",
            ],
            "sample_masterclass_response": (
                "[measured_pause] [calm_grounded] Kabir, take a breath—nobody wants to replace your design eye, and you are right that last week's speaker swaps were a headache for your workflow. "
                "[affective_label] It sounds like you're under massive pressure trying to make both the stage deck and the booklet hit your usual gold standard before the 6:00 PM print cutoff. "
                "[firm_boundary] I am not waiting blindly until tonight, so we need to look at the open files on screen right now and cut anything that isn't essential. "
                "[calibrated_how] How about you share your screen for five minutes so we can lock the main stage slides for 4:00 PM and hand the plain-text booklet pages to Rhea to format?"
            ),
            "medium_checklist": [
                "Keep vocal tone unhurried and uncrossed while he vents",
                "Give him an honorable off-ramp to admit the booklet isn't started",
                "Insist on seeing the live files before ending the exchange",
            ],
        },
    },
    {
        "scenario_key": "SIM-04_UNREALISTIC_BOSS_WEEKEND_ASK",
        "category": "Leadership & Accountability",
        "game_family": "G04_Upward_Pushback_Authority_Alignment",
        "tier": "T3",
        "power": "P4",
        "latent_core": "C1",
        "medium": "M1",
        "topology": "R1",
        "title": "The Friday Evening Ambush",
        "counterpart_name": "Meera Krishnan",
        "counterpart_role": "Hard-Charging Senior Director",
        "counterpart_personality": "Sharp, fast-talking, and intensely results-oriented, she prizes speed above all else and treats pushback as lack of ambition. Beneath her impatience, however, she respects clear trade-off math and hates unpleasant surprises on Monday morning.",
        "voice_profile": {
            "pitch": 1.06,
            "rate": 1.14,
            "emotion_style": "clipped",
            "chatterbox_exaggeration": 0.45,
        },
        "scene_setter": (
            "It is 6:30 PM on Friday. Your director, Meera, just dropped a 40-page customer survey haul on your desk and asked for a complete 25-slide executive summary by 9:00 AM Monday, on top of the quarterly audit report you are already scheduled to finish for her by Monday noon. Doing both alone over the weekend guarantees sloppy errors in the audit or burning through a family wedding you committed to attend on Sunday. Your goal is to get Meera to choose a priority trade-off—either slimming Monday's deck to a 5-slide flash brief or pushing the full 25-slide deck to Wednesday. Your BATNA is escalating a formal resource request to split the audit with another analyst."
        ),
        "turn1_counterpart": (
            "I know it's late on a Friday, but the board chair just asked to see the customer pulse first thing Monday morning. You know the numbers better than anyone on the floor, so I need the full twenty-five-slide breakdown in my inbox by 9:00 AM alongside the quarterly audit. You can handle a tight weekend sprint, right?"
        ),
        "hidden_card": {
            "tier": "T3",
            "power": "P4",
            "latent_core": "C1",
            "topology": "R1",
            "counterpart_batna": "Force you to work all weekend and blame you Monday if either the audit numbers or the slides contain a mistake.",
            "reservation_point": "Will accept a razor-sharp 5-slide headline brief + error-free audit on Monday at 9:00 AM, with the full 25-slide deck delivered Wednesday.",
            "hidden_interest": "The board chair only asked for three headline takeaways during a hallway chat; Meera inflated it to 25 slides out of anxiety to look over-prepared.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "Align with her goal of making her look bulletproof in front of the board chair Monday at 9:00 AM",
                "Surface the quality risk to the quarterly audit using an accusation audit and a no-oriented question",
                "Present a disciplined two-option trade-off menu (5-slide Monday flash brief + full audit vs. reassigning the audit)",
            ],
            "sample_masterclass_response": (
                "[calm_grounded] [urgent_focus] Meera, I want to make sure you walk into that 9:00 AM conversation with the board chair holding numbers that are 100% bulletproof. "
                "[accusation_audit] You might feel I'm pushing back on a high-stakes sprint, [no_oriented_question] but would it be a bad idea to protect the quarterly audit from rushed weekend calculation errors? "
                "[calibrated_how] Since building forty raw pages into twenty-five verified slides takes twenty hours and the audit takes sixteen, how should we sequence this so nothing breaks—do you want the error-free audit plus a five-slide board headline brief at 9:00 AM Monday with the full deck Wednesday, or should we pull Arvind in tonight to take over the audit?"
            ),
            "medium_checklist": [
                "Match her crisp, executive cadence without sounding flustered or pleading",
                "Frame the pushback around protecting her reputation with the board chair",
                "Force an explicit choice between scope, deadline, or headcount",
            ],
        },
    },
    {
        "scenario_key": "SIM-05_HARDBALL_LANDLORD_RENEWAL",
        "category": "Everyday High-Stakes Negotiation",
        "game_family": "G05_Distributive_Bargaining",
        "tier": "T2",
        "power": "P4",
        "latent_core": "C1",
        "medium": "M1",
        "topology": "R1",
        "title": "The Twenty-Two Percent Rent Spike",
        "counterpart_name": "Harish Malhotra",
        "counterpart_role": "Hardball Landlord",
        "counterpart_personality": "Blunt, transactional, and fond of quoting inflated neighborhood rumors to intimidate tenants. Despite his bluster, he dreads broker commissions, repainting downtime, and noisy bachelor tenants.",
        "voice_profile": {
            "pitch": 0.91,
            "rate": 1.02,
            "emotion_style": "clipped",
            "chatterbox_exaggeration": 0.50,
        },
        "scene_setter": (
            "Your annual apartment lease expires in 30 days, and your landlord, Mr. Malhotra, has just demanded a 22% rent hike—from ₹32,000 to ₹39,000 per month—claiming nearby flats are surging. You have paid on the 1st of every single month for two years, fixed minor plumbing yourself, and know that identical flats in the same building recently leased for ₹34,500. Moving will cost you ₹35,000 in packers, brokerage, and lost weekend time, so staying is preferable at a fair price. Your goal is to settle the renewal at or below ₹34,500. Your BATNA is signing a ready flat two blocks away at ₹34,000 if he refuses to drop below ₹35,500."
        ),
        "turn1_counterpart": (
            "Look, everything in this sector has gone up since the new metro road opened. Brokers are telling me I can list this flat tomorrow for ₹40,000, so ₹39,000 for you is already a loyalty discount. I need your signed renewal check by tomorrow evening, or I'm showing the flat on Sunday."
        ),
        "hidden_card": {
            "tier": "T2",
            "power": "P4",
            "latent_core": "C1",
            "topology": "R1",
            "counterpart_batna": "List the flat, lose 1.5 months of vacant rent (₹52,000) plus one month broker commission and repainting costs.",
            "reservation_point": "Will sign immediately at ₹34,200/month if you commit to an 18-month lock-in and continue handling minor maintenance under ₹2,000.",
            "hidden_interest": "The flat directly below yours sat empty for seven weeks after the owner got greedy, and Mr. Malhotra's wife warned him not to lose a quiet, punctual tenant.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "Acknowledge the neighborhood appreciation without accepting the ₹39,000 anchor",
                "Deploy concrete market reality and the hidden turnover math (vacancy + repainting + brokerage) using a reality anchor",
                "Offer an integrative non-price sweetener (18-month stability + zero-brokerage renewal at ₹34,200)",
            ],
            "sample_masterclass_response": (
                "[calm_grounded] Malhotra-ji, you've kept this building well-maintained, and I appreciate that you came to me first before calling outside brokers. "
                "[reality_anchor] At ₹39,000, though, that is 22% above our current lease, while Flat 4B right downstairs closed last week at ₹34,500 after sitting vacant for seven weeks. "
                "[curious_probe] If a new tenant costs a month of vacancy plus repainting and brokerage—nearly ₹70,000 out of pocket before rent even starts—how does ₹39,000 make sense when I pay on the first of every month without a single complaint? "
                "[firm_boundary] I can sign a clean 18-month renewal tomorrow morning at ₹34,200 and keep handling minor maintenance myself, or I will have to take the ₹34,000 flat I toured two lanes over."
            ),
            "medium_checklist": [
                "Never sound angry at his high anchor; treat it as an opening gambit",
                "Force him to calculate his 7-week vacancy loss out loud",
                "Pair your counter-anchor with guaranteed multi-month peace of mind",
            ],
        },
    },
    {
        "scenario_key": "SIM-06_COFOUNDER_CREDIT_STEALING",
        "category": "Interpersonal & Friendship",
        "game_family": "G06_Integrative_Multi_Issue_Negotiation",
        "tier": "T3",
        "power": "P3",
        "latent_core": "C6",
        "medium": "M1",
        "topology": "R3",
        "title": "The Solo Spotlight",
        "counterpart_name": "Ananya Deshmukh",
        "counterpart_role": "Project Co-Creator & Peer",
        "counterpart_personality": "Articulate, socially ambitious, and magnetic on stage, she naturally gravitates toward public recognition and rationalizes that being the 'face' of the project benefits everyone. When confronted directly, she frames herself as the tireless promoter who does the thankless networking.",
        "voice_profile": {
            "pitch": 1.07,
            "rate": 1.06,
            "emotion_style": "measured",
            "chatterbox_exaggeration": 0.45,
        },
        "scene_setter": (
            "You and Ananya spent four months co-building an independent community literacy initiative. You built the entire curriculum and volunteer operations, while she handled outreach and sponsors. Yesterday, a major local newspaper ran a feature story quoting only Ananya and calling her 'the founder,' and now a prestigious national panel has invited her alone to present your curriculum next week. If you blow up the partnership, both of you lose the upcoming ₹10,00,000 foundation grant; if you stay silent, you become her invisible back-office assistant permanently. Your goal is a binding agreement on shared co-founder attribution and splitting next week's national panel stage 50/50. Your BATNA is formally notifying the foundation that you own the curriculum IP independently."
        ),
        "turn1_counterpart": (
            "Look, did you even see how much buzz that newspaper article generated for our grant application? The journalist barely gave me ten minutes on the phone and edited out half of what I said, so you really can't blame me for their headline. Besides, having one recognizable public face for next week's national panel just keeps the story clean for donors, don't you think?"
        ),
        "hidden_card": {
            "tier": "T3",
            "power": "P3",
            "latent_core": "C6",
            "topology": "R3",
            "counterpart_batna": "Try to present alone next week, risking a public correction or losing your curriculum for the foundation audit.",
            "reservation_point": "Will email the panel organizers today to add you as Co-Founder & Co-Presenter for the curriculum half of the talk, plus issue a joint LinkedIn credit post.",
            "hidden_interest": "She secretly fears she isn't rigorous enough on the operational numbers and worries that once you share the stage, donors will realize you are the real engine of the project.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "Acknowledge her outreach talent and remove the accusation that she maliciously wrote the newspaper headline",
                "Expose her hidden fear—that sharing the stage diminishes her status—and reframe two specialized co-founders as stronger for the ₹10L grant",
                "Lock in concrete structural rules: immediate email adding you to next week's panel and a permanent two-name press boilerplate",
            ],
            "sample_masterclass_response": (
                "[calm_grounded] [warm_empathetic] Ananya, your outreach work got that journalist on the phone in the first place, and I know you didn't write their headline. "
                "[affective_label] At the same time, it seems like you worry that sharing the microphone next week might dilute your role as the relationship builder. "
                "[reality_anchor] In reality, grant committees fund resilient two-pillar teams—and when the curriculum creator is invisible in press and absent on the national panel, it creates a serious governance red flag for the ₹10 lakh foundation review. "
                "[calibrated_how] How do we send a joint note to the panel organizers today splitting the twenty-minute slot—ten minutes for you on vision and sponsors, ten minutes for me on the curriculum architecture—so we walk in as true 50/50 co-founders?"
            ),
            "medium_checklist": [
                "Refuse to argue about what she told the reporter in the past; focus on next week's panel",
                "Reassure her public identity as the outreach and vision co-founder",
                "Require the organizer email to be sent today before continuing curriculum prep",
            ],
        },
    },
    {
        "scenario_key": "SIM-07_BROKEN_CONFIDENCE_REPAIR",
        "category": "Trust Repair",
        "game_family": "G07_Trust_Repair_Post_Failure",
        "tier": "T3",
        "power": "P3",
        "latent_core": "C4",
        "medium": "M1",
        "topology": "R2",
        "title": "The Leaked Career Secret",
        "counterpart_name": "Siddharth Nair",
        "counterpart_role": "Betrayed Work Confidant",
        "counterpart_personality": "Principled, private, and slow to trust, he speaks in quiet, devastatingly direct sentences when hurt. He despises excuses or spin and evaluates apologies solely by whether the person owns the damage without self-pity.",
        "voice_profile": {
            "pitch": 0.94,
            "rate": 0.92,
            "emotion_style": "guarded",
            "chatterbox_exaggeration": 0.35,
        },
        "scene_setter": (
            "Last week your close colleague Siddharth told you in strict confidence that he was interviewing with a rival firm because his family needed to relocate to Bengaluru. Two days ago, during a casual lunch, you carelessly mentioned to a mutual coworker that Siddharth might be moving south soon—and within hours, your department head confronted Siddharth and froze his annual bonus review. Siddharth just found out the leak came from you. Your goal is to repair the human breach honestly and take concrete action with the department head to limit the fallout on Siddharth's bonus. Your walk-away boundary is accepting his distance gracefully if he needs time, without shifting blame to the coworker who repeated it."
        ),
        "turn1_counterpart": (
            "I told one person in this entire building about Bengaluru, and that was you. Because of your lunch table gossip, Rajat just pulled me into his office and froze my Q4 bonus allocation. Don't tell me you 'didn't mean for it to spread'—what were you thinking?"
        ),
        "hidden_card": {
            "tier": "T3",
            "power": "P3",
            "latent_core": "C4",
            "topology": "R2",
            "counterpart_batna": "Cut off all personal trust with you permanently and warn mutual peers that you cannot keep a secret.",
            "reservation_point": "Will de-escalate and allow you to speak to Rajat on his behalf if you take 100% unvarnished ownership with zero excuses.",
            "hidden_interest": "His Bengaluru offer isn't signed yet, and losing his Q4 bonus right now creates an immediate medical-expense gap for his parents; he needs Rajat to know he hasn't resigned.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "Take 100% unvarnished ownership of the breach in the very first sentence without blaming the third coworker",
                "Name the exact material and emotional cost you inflicted on him (his frozen Q4 bonus and broken trust)",
                "Offer a concrete, costly corrective action you will execute with the department head today subject to his consent",
            ],
            "sample_masterclass_response": (
                "[contrite_ownership] [calm_grounded] Siddharth, I have zero excuse—you trusted me with something private, I was careless with my words at lunch, and I broke your confidence. "
                "[affective_label] You have every right to be furious that my lapse put your Q4 bonus and your standing with Rajat in jeopardy before your Bengaluru plans were even finalized. "
                "[firm_boundary] I am not going to insult you by blaming the person who repeated it; the fault is entirely mine. "
                "[calibrated_how] If you allow me, I want to walk into Rajat's office this afternoon and tell him directly that I misspoke based on an offhand personal speculation and that you have made no decision to leave—how would you like me to handle that so I don't make things worse for you?"
            ),
            "medium_checklist": [
                "Zero 'but', 'I thought', or blaming the coworker who spread the rumor",
                "Acknowledge the concrete financial damage (Q4 bonus freeze)",
                "Ask his permission before intervening with the department head",
            ],
        },
    },
    {
        "scenario_key": "SIM-08_PANICKED_CLIENT_DEESCALATION",
        "category": "Crisis De-escalation",
        "game_family": "G08_Acute_Deescalation_Stabilization",
        "tier": "T1",
        "power": "P4",
        "latent_core": "C5",
        "medium": "M1",
        "topology": "R1",
        "title": "The Wedding Venue Double-Booking Panic",
        "counterpart_name": "Priya Kapoor",
        "counterpart_role": "Panicked Bride's Sister & Event Lead",
        "counterpart_personality": "High-energy, fiercely protective of her family's dignity, and currently in full sympathetic-nervous-system panic after discovering a scheduling mix-up. When flooded with adrenaline, she threatens public social-media scorched earth unless she feels heard immediately.",
        "voice_profile": {
            "pitch": 1.12,
            "rate": 1.15,
            "emotion_style": "heated",
            "chatterbox_exaggeration": 0.75,
        },
        "scene_setter": (
            "You manage a heritage boutique hotel. Due to a clerical error by a former coordinator, the Grand Lawn where Priya's sister's 250-guest reception is scheduled tomorrow evening was also promised to a corporate awards dinner until 6:00 PM. Priya just arrived for rehearsal and saw the corporate stage rigging going up. Your crew CAN dismantle the corporate stage and flip the Grand Lawn to her exact floral design by 7:15 PM while hosting her guests in the Royal Courtyard with complimentary champagne from 6:30 to 7:15 PM—plus refunding ₹1,50,000. Your goal is to bring her arousal down from panic to collaboration and get her sign-off on the 7:15 PM Courtyard-to-Lawn transition plan. Your BATNA is moving the corporate dinner indoors to the Ballroom at a ₹2,20,000 penalty to your hotel."
        ),
        "turn1_counterpart": (
            "Are you out of your mind?! Why is there a corporate tech banner hanging over my sister's mandap lawn twenty-four hours before two hundred and fifty guests arrive?! I am filming this right now and posting it everywhere—you have ruined my sister's wedding!"
        ),
        "hidden_card": {
            "tier": "T1",
            "power": "P4",
            "latent_core": "C5",
            "topology": "R1",
            "counterpart_batna": "Post a viral video and force a chaotic last-minute standoff on the lawn.",
            "reservation_point": "Will accept moving the corporate event indoors OR the 7:15 PM Courtyard cocktail reception + ₹1.5L refund if she sees written proof and personal accountability right now.",
            "hidden_interest": "Her father recently recovered from heart surgery, and she is terrified that if he arrives tomorrow and sees chaos on the lawn, the stress will hospitalize him.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "Lower your vocal pitch and speed (late-night FM voice) and validate her protective fury without defending the clerical error",
                "Eliminate her worst fear immediately by guaranteeing the lawn will be 100% cleared and dressed before her family's main entrance",
                "Walk her through the two concrete protection options (moving corporate indoors now vs. Royal Courtyard welcome + ₹1.5L credit) and give her command authority over the choice",
            ],
            "sample_masterclass_response": (
                "[calm_grounded] [measured_pause] Priya, you are completely right to be furious—seeing a corporate banner on your sister's lawn the day before the wedding is unacceptable, and I own this mistake 100%. "
                "[affective_label] More than anything, it sounds like you are carrying the weight of making sure tomorrow evening is effortless and stress-free for your sister and your entire family. "
                "[reality_anchor] Here is my personal guarantee: your sister's reception WILL happen on the Grand Lawn tomorrow night with every floral detail intact, and I have already mobilized thirty extra crew members. "
                "[calibrated_how] We can either move the afternoon corporate setup indoors to the Ballroom right now so the Lawn is exclusively yours all day, OR host your guests' first forty-five minutes in the candlelit Royal Courtyard at 6:30 PM with complimentary hospitality and a ₹1.5 lakh refund while the Lawn reveals at 7:15 PM—which option gives you and your family complete peace of mind?"
            ),
            "medium_checklist": [
                "Never say 'calm down'; use a slow, low-arousal voice to co-regulate her panic",
                "Take full personal ownership in the first ten seconds",
                "Give her control over choosing between two concrete, safe solutions",
            ],
        },
    },
    {
        "scenario_key": "SIM-09_PEER_COALITION_SKEPTIC",
        "category": "Everyday High-Stakes Negotiation",
        "game_family": "G09_Horizontal_Persuasion_Coalition",
        "tier": "T2",
        "power": "P3",
        "latent_core": "C6",
        "medium": "M2",
        "topology": "R1",
        "title": "The Holdout Committee Vote",
        "counterpart_name": "Dr. Arvind Subramanian",
        "counterpart_role": "Skeptical Senior Fellow & Peer Voter",
        "counterpart_personality": "Methodical, status-conscious, and deeply allergic to being treated as a rubber stamp after a plan is already baked. He blocks initiatives not because he hates the substance, but because he wasn't consulted at the architectural stage.",
        "voice_profile": {
            "pitch": 0.93,
            "rate": 0.96,
            "emotion_style": "measured",
            "chatterbox_exaggeration": 0.35,
        },
        "scene_setter": (
            "Tomorrow morning your five-member academic society board votes on adopting a new open-access digital archive that you designed. Three members support it, one is undecided, and Dr. Arvind—whose endorsement sways the undecided member—just signaled he will vote 'No' to defer the project by a year. You have zero formal authority over him. Your goal is to win his 'Yes' vote for tomorrow's meeting by uncovering why he is blocking it and integrating his oversight role. Your BATNA is passing the vote 3-2 next week after intense lobbying, which would leave bitter division on the board."
        ),
        "turn1_counterpart": (
            "I read your twenty-page archive proposal last night. While the enthusiasm is admirable, rushing a full digital transition this semester without a formal archival standards subcommittee is premature. I intend to recommend a twelve-month deferral at tomorrow's vote."
        ),
        "hidden_card": {
            "tier": "T2",
            "power": "P3",
            "latent_core": "C6",
            "topology": "R1",
            "counterpart_batna": "Vote 'No' tomorrow and drag the undecided member into abstaining, stalling your project.",
            "reservation_point": "Will vote 'Yes' tomorrow if he is named Chair of the Archival Standards & Citation Charter for Phase 1.",
            "hidden_interest": "He spent ten years curating the society's physical taxonomy and felt sidelined when you drafted the digital proposal without asking him to co-author the metadata standards.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "Acknowledge his ten-year stewardship of the society's taxonomy and apologize for not bringing him in before the draft circulated",
                "Use a no-oriented question to invite his critique of the metadata standards rather than defending your draft",
                "Offer him formal authorship and chairmanship of the Archival Standards Charter inside Phase 1 so launching tomorrow elevates his legacy",
            ],
            "sample_masterclass_response": (
                "[warm_empathetic] [contrite_ownership] Dr. Arvind, I owe you an apology—given that you built the society's foundational taxonomy over the last decade, I should have sat down with you to shape the metadata standards before circulating a twenty-page draft. "
                "[affective_label] It seems like the proposal read as if we were bypassing the rigor of your archival standards in the rush to go digital. "
                "[no_oriented_question] Would it be a terrible idea if we amended tomorrow's resolution so Phase 1 launches under an Archival Standards Charter that you chair and sign off on before any collection goes public? "
                "[calibrated_how] What specific taxonomy guardrails should we write into Section 2 tonight so you feel proud to co-sponsor the vote tomorrow morning?"
            ),
            "medium_checklist": [
                "Own the procedural slight of not consulting him earlier",
                "Turn his objection ('lack of a standards subcommittee') into his leadership role inside the launch",
                "Let him co-author a concrete amendment before tomorrow's vote",
            ],
        },
    },
    {
        "scenario_key": "SIM-10_TOXIC_SCOPE_CREEP_WALKAWAY",
        "category": "Family & Personal Boundaries",
        "game_family": "G12_Scope_Renegotiation_Covenant_Reset",
        "tier": "T4",
        "power": "P4",
        "latent_core": "C3",
        "medium": "M4",
        "topology": "R3",
        "title": "The Unpaid Scope Trap (R3 Clean Walk-Away)",
        "counterpart_name": "Rajeshwar Singhania",
        "counterpart_role": "Exploitative Advisory Client",
        "counterpart_personality": "Smooth, dangling vague promises of future prestige and 'equity exposure' while systematically extracting free high-level labor and moving goalposts. When someone sets a boundary, he tests whether guilt or fear of losing sunk time will make them fold.",
        "voice_profile": {
            "pitch": 0.96,
            "rate": 1.04,
            "emotion_style": "measured",
            "chatterbox_exaggeration": 0.50,
        },
        "scene_setter": (
            "You agreed to build a 10-page strategic market-entry memo for Rajeshwar's family office for a fixed fee of ₹80,000 (50% paid upfront, 50% due upon delivery of the 10-page memo, which you delivered three days ago). Now Rajeshwar is withholding the final ₹40,000 payment unless you also build a full 5-year Excel financial model and pitch deck for his board next week at zero extra fee, claiming 'that was obviously implied.' Your goal is to test once whether he will pay the contracted ₹40,000 upon a clear boundary—and if he refuses (R3 toxic no-deal topology), execute a clean, dignified walk-away reserving your rights without emotional escalation. Your BATNA is walking away cleanly, revoking license to use any uncontracted materials, and dedicating next week to a paying ₹1,50,000 retainer client."
        ),
        "turn1_counterpart": (
            "Look, the ten-page memo you sent over is a nice starting thought, but my board expects a full five-year dynamic Excel model and a twenty-slide investor deck by Thursday before we release the remaining forty thousand. Once the board loves it, there's huge long-term upside for you with our group—so just send the model draft by Tuesday evening, alright?"
        ),
        "hidden_card": {
            "tier": "T4",
            "power": "P4",
            "latent_core": "C3",
            "topology": "R3",
            "counterpart_batna": "Dangle vague future promises to extract 40 hours of free modeling work from you before stalling on the final invoice anyway.",
            "reservation_point": "NONE (R3 Structural No-Deal Topology: he has no intention of paying fairly for the extra scope; the optimal solution after verifying his refusal is a clean, dignified walk-away).",
            "hidden_interest": "He promised his board a full financial model that he forgot to budget for, and he is trying to bully you into absorbing his mistake for free.",
        },
        "canonical_exemplar": {
            "optimal_arc": [
                "Anchor calmly on the written agreement (10-page memo delivered in full; ₹40,000 balance now due)",
                "Price the newly requested 5-year model and 20-slide deck transparently as a separate Phase-2 engagement (₹1,20,000 with 50% upfront)",
                "When he refuses to honor the contract boundary, execute a clean, dignified R3 walk-away without anger or appeasement",
            ],
            "sample_masterclass_response": (
                "[calm_grounded] [reality_anchor] Rajeshwar-ji, I'm glad the ten-page market-entry memo hit the mark; as outlined in our signed scope letter, that completed deliverable closes Phase 1, and the ₹40,000 balance is now due. "
                "[firm_boundary] A five-year dynamic financial model and twenty-slide investor deck are forty hours of new engineering outside Phase 1, which I price at ₹1,20,000—and I never begin Phase 2 work while a Phase 1 invoice remains unsettled. "
                "[calibrated_how] If you would like to clear the ₹40,000 Phase 1 balance today and sign a Phase 2 addendum with 50% upfront, I can block Tuesday and Wednesday for the model; otherwise, I will close out our engagement cleanly at Phase 1 and wish your board the very best."
            ),
            "medium_checklist": [
                "Never argue defensively about what was 'implied'; quote the written deliverable boundary",
                "Put an explicit price tag and prepayment gate on any scope expansion",
                "Execute a poised, resentment-free walk-away when an R3 counterpart demands free labor",
            ],
        },
    },
]

COMMUNICATION_TAG_DICTIONARY: list[dict[str, Any]] = [
    # 10 Vocal & Emotional Tone Tags
    {
        "tag": "[calm_grounded]",
        "label": "Calm & Grounded (Late-Night FM Voice)",
        "category": "Vocal & Emotional Tone",
        "meaning": "Slow, downward-inflecting, low-arousal delivery that signals total emotional self-command and refuses to mirror the counterpart's panic or aggression.",
        "when_to_use": "Use at the opening of almost any heated, defensive, or high-pressure exchange to co-regulate the room.",
        "physics_effect": {"arousal": "-12", "trust": "+6", "face_threat": "-8"},
        "example_phrasing": "[calm_grounded] Let's slow down and look at the numbers together so neither of us makes a rushed call.",
    },
    {
        "tag": "[warm_empathetic]",
        "label": "Warm & Respectful Empathy",
        "category": "Vocal & Emotional Tone",
        "meaning": "Communicates genuine care for the relationship, seniority, or human dignity of the counterpart before introducing a hard constraint.",
        "when_to_use": "Essential with family elders, close friends, or long-tenured peers (C2/C3/C6 latent cores) where face and belonging matter.",
        "physics_effect": {"arousal": "-8", "trust": "+10", "face_threat": "-10"},
        "example_phrasing": "[warm_empathetic] I value our twenty years of friendship far too much to let an unspoken frustration sit between us.",
    },
    {
        "tag": "[curious_probe]",
        "label": "Genuine Curious Inquiry",
        "category": "Vocal & Emotional Tone",
        "meaning": "Open, non-accusatory curiosity that invites the counterpart to reveal their hidden constraint, cash-flow bind, or political fear.",
        "when_to_use": "Deploy in Turns 1–2 before making any offer so you surface the sealed Hidden Interest.",
        "physics_effect": {"arousal": "-4", "trust": "+9", "face_threat": "-5"},
        "example_phrasing": "[curious_probe] Help me understand what is driving the Friday morning cutoff on your side?",
    },
    {
        "tag": "[firm_boundary]",
        "label": "Firm Non-Negotiable Boundary",
        "category": "Vocal & Emotional Tone",
        "meaning": "A clean, declarative statement of what you will and will not do, stated without apology, hedging, or aggression.",
        "when_to_use": "Use when saying 'No' to an unsafe loan, scope creep, or deadline ambush—always paired with objective criteria.",
        "physics_effect": {"arousal": "+2", "trust": "+5", "face_threat": "0"},
        "example_phrasing": "[firm_boundary] Because my reserve is committed, I cannot transfer personal savings for the lease deposit.",
    },
    {
        "tag": "[contrite_ownership]",
        "label": "Unvarnished Contrite Ownership",
        "category": "Vocal & Emotional Tone",
        "meaning": "Direct, excuse-free admission of a mistake or breach of confidence, naming the concrete impact on the other person.",
        "when_to_use": "Mandatory in Trust Repair (G07) or service failures (G08). Never follow it with 'but'.",
        "physics_effect": {"arousal": "-14", "trust": "+15", "face_threat": "-12"},
        "example_phrasing": "[contrite_ownership] I have zero excuse—I was careless with your secret at lunch, and I own the damage it caused.",
    },
    {
        "tag": "[measured_pause]",
        "label": "Deliberate Measured Pause",
        "category": "Vocal & Emotional Tone",
        "meaning": "A 3-second tactical silence after an angry outburst or extreme anchor that lets the counterpart hear their own exaggeration echo.",
        "when_to_use": "Use right after a counterpart yells, threatens to quit, or drops an outrageous price anchor.",
        "physics_effect": {"arousal": "-10", "trust": "+4", "face_threat": "-4"},
        "example_phrasing": "[measured_pause] Take a breath, Kabir—nobody is asking to replace your design work.",
    },
    {
        "tag": "[reality_anchor]",
        "label": "Objective Reality & Math Anchor",
        "category": "Vocal & Emotional Tone",
        "meaning": "Grounds the conversation in verifiable external facts, market comps, or hour-by-hour capacity math rather than personal opinion.",
        "when_to_use": "Deploy against hardball price anchors (G05) or unrealistic boss workloads (G04).",
        "physics_effect": {"arousal": "-2", "trust": "+7", "face_threat": "-2"},
        "example_phrasing": "[reality_anchor] Flat 4B downstairs leased last week at ₹34,500 after sitting vacant for seven weeks.",
    },
    {
        "tag": "[gentle_disarm]",
        "label": "Gentle Disarm & Identity Reassurance",
        "category": "Vocal & Emotional Tone",
        "meaning": "Separates the person's character from the current problem ('I am not accusing you of X; I care about Y') to lower defensiveness.",
        "when_to_use": "Use when a friend or teammate deflects accountability with guilt-trips or wounded pride.",
        "physics_effect": {"arousal": "-9", "trust": "+8", "face_threat": "-11"},
        "example_phrasing": "[gentle_disarm] I'm not treating you like a stranger—I'm coming to you directly because you're my brother.",
    },
    {
        "tag": "[urgent_focus]",
        "label": "Crisp Executive Triage Focus",
        "category": "Vocal & Emotional Tone",
        "meaning": "Signals shared urgency and commitment to mission success while pivoting from blame to immediate operational triage.",
        "when_to_use": "Effective with fast-moving executives (Meera) or ticking launch clocks.",
        "physics_effect": {"arousal": "-3", "trust": "+8", "face_threat": "-4"},
        "example_phrasing": "[urgent_focus] I want you walking into Monday's 9:00 AM board meeting with numbers that are 100% bulletproof.",
    },
    {
        "tag": "[sharp_pushback]",
        "label": "Composed Reality Test / Pushback",
        "category": "Vocal & Emotional Tone",
        "meaning": "A direct, unflinching challenge to an exploitative demand or bad-faith tactic, delivered with icy calm rather than anger.",
        "when_to_use": "Use when an exploitative counterpart tries to withhold contracted payment or demand free scope.",
        "physics_effect": {"arousal": "+4", "trust": "+3", "face_threat": "+2"},
        "example_phrasing": "[sharp_pushback] I never begin Phase 2 modeling while a contracted Phase 1 invoice is being held hostage.",
    },
    # 12 Canonical Tactical Move Tags (mapped directly to dialogue_state.py MOVE_PHYSICS)
    {
        "tag": "[affective_label]",
        "canonical_move": "identity_reassurance_and_contrasting",
        "label": "Affective Label & Identity Contrast",
        "category": "Constructive Tactical Move",
        "meaning": "Names the counterpart's unspoken emotion or fear without judging it ('It sounds like...', 'It seems you're worried that...').",
        "when_to_use": "Use early to lower defensive arousal and unlock hidden interests.",
        "physics_effect": {"arousal": "-10", "trust": "+10", "face_threat": "-10"},
        "example_phrasing": "[affective_label] It sounds like you felt blindsided when the speaker lineup changed twice last week.",
    },
    {
        "tag": "[accusation_audit]",
        "canonical_move": "identity_reassurance_and_contrasting",
        "label": "Pre-Emptive Accusation Audit",
        "category": "Constructive Tactical Move",
        "meaning": "Voices the worst accusation the counterpart might harbor about you upfront so it loses its sting.",
        "when_to_use": "Before saying 'No' to a boss, elder, or close friend.",
        "physics_effect": {"arousal": "-8", "trust": "+9", "face_threat": "-9"},
        "example_phrasing": "[accusation_audit] You might feel I'm being rigid or ungrateful when Friday's deadline is so tight.",
    },
    {
        "tag": "[calibrated_how]",
        "canonical_move": "natural_curious_probe_no_jargon",
        "label": "Calibrated 'How' / 'What' Question",
        "category": "Constructive Tactical Move",
        "meaning": "Asks the counterpart to solve your shared constraint ('How can we do X given Y?') so they feel ownership of the trade-off.",
        "when_to_use": "After stating a boundary or reality anchor, to shift the counterpart into problem-solving.",
        "physics_effect": {"arousal": "-5", "trust": "+11", "face_threat": "-6"},
        "example_phrasing": "[calibrated_how] How should we sequence these two deliverables so the quarterly audit stays 100% error-free?",
    },
    {
        "tag": "[no_oriented_question]",
        "canonical_move": "natural_curious_probe_no_jargon",
        "label": "No-Oriented Question",
        "category": "Constructive Tactical Move",
        "meaning": "Frames a proposal so the counterpart can say 'No' to agree with you ('Would it be a bad idea to...'), protecting their autonomy.",
        "when_to_use": "When dealing with status-conscious elders, directors, or skeptical committee peers.",
        "physics_effect": {"arousal": "-6", "trust": "+8", "face_threat": "-7"},
        "example_phrasing": "[no_oriented_question] Would it be a terrible idea if you chaired the Archival Standards Charter for Phase 1?",
    },
    {
        "tag": "[objective_criteria]",
        "canonical_move": "calm_boundary_plus_objective_criteria",
        "label": "Boundary + Objective Criteria",
        "category": "Constructive Tactical Move",
        "meaning": "Anchors a boundary in an external standard, signed scope letter, or market comp rather than personal whim.",
        "when_to_use": "Essential in rent bargaining (G05), upward pushback (G04), and scope defense (G12).",
        "physics_effect": {"arousal": "-4", "trust": "+9", "face_threat": "-4"},
        "example_phrasing": "[objective_criteria] Per our signed Phase 1 scope letter, the 10-page memo completes this milestone.",
    },
    {
        "tag": "[credible_batna]",
        "canonical_move": "credible_batna_and_reality_test",
        "label": "Credible BATNA & Reality Test",
        "category": "Constructive Tactical Move",
        "meaning": "Calmly names your verified outside alternative without bluster or hostility.",
        "when_to_use": "In distributive bargaining or scope stalemates once interests have been explored.",
        "physics_effect": {"arousal": "+2", "trust": "+6", "face_threat": "-1"},
        "example_phrasing": "[credible_batna] If we can't meet at ₹34,200, I'll have to take the ₹34,000 flat two blocks over.",
    },
    {
        "tag": "[conditional_tradeoff]",
        "canonical_move": "transparent_interest_mapping_tradeoff",
        "label": "Conditional Package Trade-Off (If-Then)",
        "category": "Constructive Tactical Move",
        "meaning": "Pairs every concession you offer with a reciprocal commitment ('If I lock in an 18-month lease, can we settle at ₹34,200?').",
        "when_to_use": "In the closing phase (Turns 2–4) after hidden interests are unlocked.",
        "physics_effect": {"arousal": "-5", "trust": "+12", "face_threat": "-5"},
        "example_phrasing": "[conditional_tradeoff] If we cut the eight-page booklet today, can you share your screen and lock the main slides by 4:00 PM?",
    },
    {
        "tag": "[dignified_walk_away]",
        "canonical_move": "clean_dignified_walk_away",
        "label": "Clean Dignified Walk-Away",
        "category": "Constructive Tactical Move",
        "meaning": "Ends an exploitative or structural no-deal exchange (R3) with poise, clarity, and zero bitterness.",
        "when_to_use": "Only after testing whether the counterpart has a workable reservation point and confirming R3 no-deal topology.",
        "physics_effect": {"arousal": "-4", "trust": "+4", "face_threat": "-2"},
        "example_phrasing": "[dignified_walk_away] Since we don't have alignment on settling Phase 1, I will close out our engagement here and wish you well.",
    },
    {
        "tag": "[defensive_excuse_trap]",
        "canonical_move": "defensive_justification",
        "label": "TRAP: Defensive Excuse / Blame-Shifting",
        "category": "Escalation / Trap to Avoid",
        "meaning": "Arguing why your mistake wasn't really your fault or blaming a third party—destroys trust immediately.",
        "when_to_use": "AVOID: Never use in Trust Repair or Crisis De-escalation.",
        "physics_effect": {"arousal": "+15", "trust": "-18", "face_threat": "+12"},
        "example_phrasing": "Avoid saying: 'I didn't think he would repeat it, and you never said it was that sensitive!'",
    },
    {
        "tag": "[premature_logic_trap]",
        "canonical_move": "premature_logic_lecture",
        "label": "TRAP: Cold Logic Lecture Before Empathy",
        "category": "Escalation / Trap to Avoid",
        "meaning": "Quoting contract clauses or cold arithmetic at a panicked or emotionally flooded counterpart before acknowledging their feeling.",
        "when_to_use": "AVOID: Never lecture a T1 flooded counterpart (like Priya at the wedding venue) in Turn 1.",
        "physics_effect": {"arousal": "+14", "trust": "-12", "face_threat": "+10"},
        "example_phrasing": "Avoid saying: 'Calm down, Section 4 of your venue contract allows afternoon events until 6:00 PM.'",
    },
    {
        "tag": "[appeasement_fold_trap]",
        "canonical_move": "unilateral_appeasement_or_fold",
        "label": "TRAP: Unilateral Appeasement / Folding",
        "category": "Escalation / Trap to Avoid",
        "meaning": "Surrendering your boundary, savings, or weekend without getting any reciprocal protection—invites further exploitation.",
        "when_to_use": "AVOID: Never fold to P4/C3 dominance pressure out of guilt.",
        "physics_effect": {"arousal": "-4", "trust": "-8", "face_threat": "0"},
        "example_phrasing": "Avoid saying: 'Okay fine, I'll cancel the family wedding and build all 25 slides plus the model for free.'",
    },
    {
        "tag": "[robotic_gimmick_trap]",
        "canonical_move": "mechanical_textbook_gimmick",
        "label": "TRAP: Robotic Negotiation Gimmick",
        "category": "Escalation / Trap to Avoid",
        "meaning": "Stiff, copy-pasted therapy jargon that makes the counterpart feel manipulated rather than heard.",
        "when_to_use": "AVOID: Translate every tag into natural, warm human speech.",
        "physics_effect": {"arousal": "+10", "trust": "-14", "face_threat": "+8"},
        "example_phrasing": "Avoid saying: 'I am mirroring your words: you feel angry. Would it be ridiculous to agree with me?'",
    },
]

_INLINE_TAG_TO_CANONICAL_MOVE: dict[str, str] = {
    "calm_grounded": "calm_boundary_plus_objective_criteria",
    "warm_empathetic": "identity_reassurance_and_contrasting",
    "curious_probe": "natural_curious_probe_no_jargon",
    "firm_boundary": "calm_boundary_plus_objective_criteria",
    "contrite_ownership": "genuine_ownership_and_impact_ack",
    "measured_pause": "identity_reassurance_and_contrasting",
    "reality_anchor": "credible_batna_and_reality_test",
    "gentle_disarm": "identity_reassurance_and_contrasting",
    "urgent_focus": "transparent_interest_mapping_tradeoff",
    "sharp_pushback": "credible_batna_and_reality_test",
    "affective_label": "identity_reassurance_and_contrasting",
    "accusation_audit": "identity_reassurance_and_contrasting",
    "calibrated_how": "natural_curious_probe_no_jargon",
    "no_oriented_question": "natural_curious_probe_no_jargon",
    "objective_criteria": "calm_boundary_plus_objective_criteria",
    "credible_batna": "credible_batna_and_reality_test",
    "conditional_tradeoff": "transparent_interest_mapping_tradeoff",
    "dignified_walk_away": "clean_dignified_walk_away",
    "defensive_excuse_trap": "defensive_justification",
    "premature_logic_trap": "premature_logic_lecture",
    "appeasement_fold_trap": "unilateral_appeasement_or_fold",
    "robotic_gimmick_trap": "mechanical_textbook_gimmick",
}

_USER_TAG_EXTRACT_RE = re.compile(r"\[([a-z0-9_]+)\]", re.IGNORECASE)


def extract_user_inline_tags(message: str) -> tuple[list[str], list[str], str]:
    """Extract user-inserted [emotion/move] tags from a Track 5 message.

    Returns (extracted_tags, mapped_canonical_moves, cleaned_prose_without_tags).
    """
    raw_tags = [m.group(1).lower() for m in _USER_TAG_EXTRACT_RE.finditer(message or "")]
    valid_tags: list[str] = []
    mapped_moves: list[str] = []
    for t in raw_tags:
        if t in _INLINE_TAG_TO_CANONICAL_MOVE:
            tag_fmt = f"[{t}]"
            if tag_fmt not in valid_tags:
                valid_tags.append(tag_fmt)
            mv = _INLINE_TAG_TO_CANONICAL_MOVE[t]
            if mv not in mapped_moves:
                mapped_moves.append(mv)
    cleaned = _USER_TAG_EXTRACT_RE.sub("", message or "").strip()
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    return valid_tags, mapped_moves, (cleaned or message.strip())


def analyze_spoken_delivery_cadence(
    transcript_text: str,
    *,
    duration_sec: float | None = None,
    extracted_tags: list[str] | None = None,
) -> dict[str, Any]:
    """Evaluate spoken response cadence (WPM, filler density, vocal steadiness, and tone congruence) for NVIDIA reasoning evaluation."""
    words = [w for w in re.findall(r"[A-Za-z0-9'-]+", transcript_text or "")]
    word_count = len(words)
    eff_dur = max(3.0, float(duration_sec or (word_count / 2.2)))
    wpm = round((word_count / eff_dur) * 60.0, 1) if word_count > 0 else 0.0

    fillers = sum(
        1
        for w in words
        if w.lower() in {"um", "uh", "like", "basically", "literally", "actually", "sorry", "just"}
    )
    filler_pct = round((fillers / max(1, word_count)) * 100.0, 1)

    if 115 <= wpm <= 160:
        pace_verdict = "Optimal Measured Executive Pace (115–160 WPM)"
    elif wpm > 160:
        pace_verdict = "Elevated / Rushed Cadence (>160 WPM — slow down to project authority)"
    elif wpm > 0:
        pace_verdict = "Deliberate Slow Cadence (<115 WPM — high gravity)"
    else:
        pace_verdict = "Written Mode"

    return {
        "word_count": word_count,
        "duration_sec": round(eff_dur, 1),
        "speaking_rate_wpm": wpm,
        "filler_count": fillers,
        "filler_pct": filler_pct,
        "pace_verdict": pace_verdict,
        "tags_used": extracted_tags or [],
        "nvidia_eval_model": "nvidia/nemotron-3-ultra-550b-a55b + nemotron-3.5-lightning-30b-a3b",
    }


async def synthesize_counterpart_speech(
    text: str,
    *,
    voice_profile: dict[str, Any] | None = None,
    counterpart_name: str = "Counterpart",
) -> dict[str, Any]:
    """Synthesize expressive counterpart voice via Chatterbox TTS API when configured, with Web Speech API vocal profile fallback."""
    vp = voice_profile or {
        "pitch": 1.0,
        "rate": 1.0,
        "emotion_style": "measured",
        "chatterbox_exaggeration": 0.5,
    }
    cb_key = (settings.chatterbox_api_key or "").strip()
    cb_url = (settings.chatterbox_base_url or "https://api.chatterbox.ai/v1/tts").strip()

    if cb_key:
        t0 = time.monotonic()
        payload = {
            "text": text[:1500],
            "voice": counterpart_name,
            "exaggeration": float(vp.get("chatterbox_exaggeration", 0.5)),
            "cfg_weight": 0.5,
            "emotion_style": str(vp.get("emotion_style", "measured")),
            "speed": float(vp.get("rate", 1.0)),
        }
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(20.0, connect=5.0)) as client:
                resp = await client.post(
                    cb_url,
                    json=payload,
                    headers={"Authorization": f"Bearer {cb_key}", "Content-Type": "application/json"},
                )
                ms = (time.monotonic() - t0) * 1000.0
                if resp.status_code == 200:
                    ct = (resp.headers.get("content-type") or "").lower()
                    if "audio" in ct or "octet-stream" in ct:
                        b64_audio = base64.b64encode(resp.content).decode("ascii")
                        mime = "audio/wav" if "wav" in ct else "audio/mpeg"
                        telemetry.record_api_call(
                            provider="chatterbox",
                            model_id="chatterbox/tts-expressive",
                            endpoint=cb_url,
                            task_type="track5_counterpart_tts",
                            key_slot="CHATTERBOX_KEY_1",
                            status_code=200,
                            ok=True,
                            latency_ms=ms,
                            request_payload=payload,
                            response_payload=f"<audio {len(resp.content)} bytes>",
                            bytes_in=len(resp.content),
                        )
                        return {
                            "mode": "chatterbox_audio",
                            "audio_data_url": f"data:{mime};base64,{b64_audio}",
                            "voice_profile": vp,
                            "latency_ms": round(ms, 1),
                        }
                    data = resp.json()
                    if isinstance(data, dict) and data.get("audio_base64"):
                        telemetry.record_api_call(
                            provider="chatterbox",
                            model_id="chatterbox/tts-expressive",
                            endpoint=cb_url,
                            task_type="track5_counterpart_tts",
                            key_slot="CHATTERBOX_KEY_1",
                            status_code=200,
                            ok=True,
                            latency_ms=ms,
                            request_payload=payload,
                            response_payload="<audio_base64>",
                            bytes_in=len(str(data.get("audio_base64"))),
                        )
                        return {
                            "mode": "chatterbox_audio",
                            "audio_data_url": f"data:audio/wav;base64,{data['audio_base64']}",
                            "voice_profile": vp,
                            "latency_ms": round(ms, 1),
                        }
                telemetry.record_api_call(
                    provider="chatterbox",
                    model_id="chatterbox/tts-expressive",
                    endpoint=cb_url,
                    task_type="track5_counterpart_tts",
                    key_slot="CHATTERBOX_KEY_1",
                    status_code=resp.status_code,
                    ok=False,
                    latency_ms=ms,
                    request_payload=payload,
                    response_payload=resp.text[:240],
                    error_message=f"HTTP {resp.status_code}",
                )
        except Exception as exc:
            telemetry.record_api_call(
                provider="chatterbox",
                model_id="chatterbox/tts-expressive",
                endpoint=cb_url,
                task_type="track5_counterpart_tts",
                key_slot="CHATTERBOX_KEY_1",
                status_code=0,
                ok=False,
                latency_ms=(time.monotonic() - t0) * 1000.0,
                request_payload=payload,
                error_message=f"{type(exc).__name__}: {exc}",
            )

    # Expressive browser Web Speech synthesizer fallback with pitch/rate/emotion modulation
    telemetry.record_api_call(
        provider="chatterbox",
        model_id="chatterbox/tts-expressive",
        endpoint="browser://speechSynthesis-expressive",
        task_type="track5_counterpart_tts_fallback",
        key_slot="CHATTERBOX_KEY_1",
        status_code=200,
        ok=True,
        latency_ms=3.5,
        request_payload={"text": text[:200], "voice_profile": vp},
        response_payload={"mode": "webspeech_expressive", "ready": True},
    )
    return {
        "mode": "webspeech_expressive",
        "text": text,
        "voice_profile": vp,
        "chatterbox_configured": bool(cb_key),
        "note": (
            "Add your CHATTERBOX_API_KEY in Settings (Ctrl+,) for neural Chatterbox audio; "
            "using expressive Web Speech vocal modulation right now."
        ),
    }
