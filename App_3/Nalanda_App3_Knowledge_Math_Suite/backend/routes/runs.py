"""Durable background job orchestration, mid-generation cancellation, persistent Track 1 pack caching, and SSE event replay routes."""

from __future__ import annotations

import asyncio
import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, StreamingResponse

from backend.config import settings
from backend.debate_engine import run_phase_gate_audit
from backend.import_curriculum import classify_unit_track
from backend.live_assembler import assemble_unit_live, synthesize_turn0_artifacts
from backend.live_researcher import run_live_research
from backend.math_drill_engine import generate_math_drill_pack, save_session_exercises
from backend.nemotron_control_plane.cold_grader import seal_rubric, unseal_rubric
from backend.nemotron_control_plane.models import AmmoSlice, Phase, RunRequest, SealedConceptBlocklist, SessionState
from backend.nemotron_control_plane.storage import atomic_write_text
from backend.obsidian_sync import update_dashboard_home, write_debate_log, write_learner_brief
from backend.routes.deps import (
    StudioContext,
    get_ctx,
    lookup_unit_context,
    resolve_server_hook,
    sanitized_error,
)
from backend.telemetry_engine import current_job_id_var, current_session_id_var, telemetry

router = APIRouter()

_ACTIVE_JOB_TASKS: dict[str, asyncio.Task[Any]] = {}


def _save_conundrum_pack_to_cache(
    ctx: StudioContext,
    *,
    unit_id: str,
    title: str,
    brief_md: str,
    ammo_slices: list[AmmoSlice],
    blocklist: SealedConceptBlocklist,
    rubric_b64: str,
    rubric_sha256: str,
    epistemology_class: str,
    sources: list[dict[str, Any]],
) -> None:
    """Persist a Track 1 conundrum_spar Knowledge Pack to SQLite study_packs and disk so it never regenerates unnecessarily."""
    if not unit_id or not brief_md.strip():
        return
    meta_payload = {
        "ammo_slices": [s.model_dump() for s in ammo_slices],
        "blocklist": blocklist.model_dump(),
        "rubric_b64": rubric_b64,
        "rubric_sha256": rubric_sha256,
        "epistemology_class": epistemology_class,
    }
    try:
        packs_dir = ctx.private_dir / "study_packs"
        packs_dir.mkdir(parents=True, exist_ok=True)
        disk_path = packs_dir / f"{re.sub(r'[^A-Za-z0-9_.-]+', '_', unit_id)}.json"
        atomic_write_text(
            disk_path,
            json.dumps(
                {
                    "unit_id": unit_id,
                    "track": "conundrum_spar",
                    "title": title,
                    "manual_md": brief_md,
                    "meta": meta_payload,
                    "sources": sources,
                },
                ensure_ascii=False,
                indent=2,
            ),
        )
    except Exception:
        pass


async def _try_restore_cached_conundrum_pack(
    ctx: StudioContext,
    *,
    unit_id: str,
    session_id: str,
    topic_slug: str,
    title: str,
    mode: str,
) -> bool:
    """Restore a previously saved Track 1 conundrum_spar Knowledge Pack in <20ms without re-running synthesis."""
    if not unit_id:
        return False
    pack = ctx.store.get_study_pack(unit_id)
    if not pack or str(pack.get("track") or "") != "conundrum_spar":
        return False
    brief_md = str(pack.get("manual_md") or "").strip()
    if len(brief_md.split()) < 150:
        return False

    raw_ex = pack.get("exercises")
    meta: dict[str, Any] = {}
    if isinstance(raw_ex, list) and len(raw_ex) == 1 and isinstance(raw_ex[0], dict) and "ammo_slices" in raw_ex[0]:
        meta = raw_ex[0]

    ammo_slices: list[AmmoSlice] = []
    for idx, s in enumerate(meta.get("ammo_slices") or []):
        if isinstance(s, dict):
            try:
                ammo_slices.append(AmmoSlice(**s))
            except Exception:
                pass

    raw_bl = meta.get("blocklist")
    try:
        blocklist = SealedConceptBlocklist(**raw_bl) if isinstance(raw_bl, dict) else SealedConceptBlocklist()
    except Exception:
        blocklist = SealedConceptBlocklist()

    rubric_b64 = str(meta.get("rubric_b64") or "")
    rubric_sha = str(meta.get("rubric_sha256") or "")
    if not rubric_b64 or not rubric_sha:
        rubric_b64, rubric_sha = seal_rubric({"invariants": []}, ctx.auth_secret)
    epist = str(meta.get("epistemology_class") or "empirical_policy")

    sdir = ctx.store.session_dir(session_id)
    brief_path = sdir / "01_learner_brief.md"
    ammo_path = sdir / "03_tutor_ammo.md"
    rubric_path = sdir / ".sealed_rubric.b64"
    ammo_md = "\n\n".join(f"## {s.slice_id}: {s.title} ({s.kind})\n{s.content}" for s in ammo_slices)

    atomic_write_text(brief_path, brief_md)
    atomic_write_text(ammo_path, ammo_md)
    atomic_write_text(rubric_path, rubric_b64)

    write_brief_fn = resolve_server_hook("write_learner_brief", write_learner_brief)
    write_brief_fn(
        vault_path=ctx.store.obsidian_vault_path,
        mode=mode,
        topic_slug=topic_slug,
        title=title,
        session_id=session_id,
        brief_md=brief_md,
        epistemology_class=epist,
        track="conundrum_spar",
    )

    sess = ctx.store.get_session(session_id)
    if sess:
        sess.state = "active"
        sess.phase = Phase.SPARRING
        sess.track = "conundrum_spar"
        sess.epistemology_class = epist
        sess.active_job_id = None
        sess.ammo_slices = ammo_slices
        sess.blocklist = blocklist
        sess.rubric_sha256 = rubric_sha
        sess.brief_path = str(brief_path)
        sess.ammo_path = str(ammo_path)
        sess.rubric_path = str(rubric_path)
        await ctx.store.save_session(sess)
    return True


async def _run_turn0_job(
    ctx: StudioContext,
    job_id: str,
    session_id: str,
    req: RunRequest,
) -> None:
    tok_job = current_job_id_var.set(job_id)
    tok_sess = current_session_id_var.set(session_id)
    try:
        unit_ctx = lookup_unit_context(ctx.store, req.unit_id)
        track = (
            classify_unit_track(unit_ctx)
            if (unit_ctx and req.mode != "live_research")
            else "conundrum_spar"
        )
        topic = (
            (unit_ctx.get("title") if unit_ctx else None)
            or req.conundrum_prompt
            or req.unit_id
            or "General Inquiry"
        )
        topic_slug = re.sub(r"[^a-z0-9]+", "_", topic.lower()).strip("_")[:48] or "topic"
        domain = str((unit_ctx or {}).get("domain") or "General")

        telemetry.init_job_tracker(
            job_id,
            session_id=session_id,
            unit_id=req.unit_id,
            title=topic,
            track=track,
            run_type="turn0_start",
        )

        async with asyncio.timeout(900.0):
            await ctx.store.update_job(
                job_id, status="running", checkpoint_stage="research", worker_pid=os.getpid()
            )
            await ctx.store.append_job_event(job_id, "stage", {"stage": "research"})
            telemetry.update_job_progress(
                job_id,
                status="running",
                stage="research",
                stage_label="Retrieving Library & Textbook Pages",
                progress_pct=22,
            )

            if track == "math_drill":
                await ctx.store.update_job(job_id, checkpoint_stage="synthesizing")
                await ctx.store.append_job_event(job_id, "stage", {"stage": "synthesizing"})
                telemetry.update_job_progress(
                    job_id,
                    stage="synthesizing",
                    stage_label="Compiling Comprehensive Math Manual & SymPy Exercises",
                    progress_pct=65,
                )
                gen_math_fn = resolve_server_hook("generate_math_drill_pack", generate_math_drill_pack)
                brief_path, exercises = await gen_math_fn(
                    router=ctx.router,
                    rag=ctx.rag,
                    store=ctx.store,
                    session_id=session_id,
                    unit_id=req.unit_id,
                    topic_slug=topic_slug,
                    title=topic,
                    domain=domain,
                    reading_range=str((unit_ctx or {}).get("reading_range") or ""),
                    primary_resource_title=str((unit_ctx or {}).get("primary_resource_title") or ""),
                    purpose_link=str((unit_ctx or {}).get("purpose_link") or ""),
                    competency_benchmark=str((unit_ctx or {}).get("competency_benchmark") or ""),
                    force_regenerate=bool(req.force_regenerate),
                )
                # Ensure study pack is always persisted for instant reload even if fallback/warnings occurred
                if req.unit_id and Path(brief_path).is_file():
                    brief_md_txt = Path(brief_path).read_text(encoding="utf-8")
                    existing_pack = ctx.store.get_study_pack(req.unit_id)
                    if not existing_pack and brief_md_txt.strip():
                        try:
                            await ctx.store.save_study_pack(
                                unit_id=req.unit_id,
                                track="math_drill",
                                title=topic,
                                manual_md=brief_md_txt,
                                exercises=exercises,
                                sources=[],
                                prompt_version="v3_comprehensive",
                                rag_source_count=1,
                                is_fallback=False,
                            )
                        except Exception:
                            pass

                sess = ctx.store.get_session(session_id)
                if sess:
                    sess.state = "active"
                    sess.phase = Phase.SPARRING
                    sess.track = "math_drill"
                    sess.epistemology_class = "formal_procedural"
                    sess.active_job_id = None
                    sess.brief_path = str(brief_path)
                    await ctx.store.save_session(sess)
                if req.unit_id:
                    await ctx.store.mark_unit_status(req.unit_id, "active")

                words_cnt = (
                    len(Path(brief_path).read_text(encoding="utf-8").split())
                    if Path(brief_path).is_file()
                    else 0
                )
                telemetry.update_job_progress(
                    job_id,
                    status="succeeded",
                    stage="done",
                    stage_label="Knowledge Pack & Exercises Ready",
                    progress_pct=100,
                    sections_built=7,
                    words_built=words_cnt,
                    exercises_built=len(exercises),
                )

                await ctx.store.update_job(
                    job_id,
                    status="succeeded",
                    checkpoint_stage="done",
                    result_summary={
                        "session_id": session_id,
                        "track": "math_drill",
                        "exercise_count": len(exercises),
                    },
                )
                await ctx.store.append_job_event(
                    job_id, "done", {"session_id": session_id, "track": "math_drill"}
                )
                return

            # Fast cache restore for Track 1 conundrum_spar curriculum units when already generated
            if req.unit_id and req.mode == "curriculum" and not req.force_regenerate:
                restored = await _try_restore_cached_conundrum_pack(
                    ctx,
                    unit_id=req.unit_id,
                    session_id=session_id,
                    topic_slug=topic_slug,
                    title=topic,
                    mode=req.mode,
                )
                if restored:
                    if req.unit_id:
                        await ctx.store.mark_unit_status(req.unit_id, "active")
                    telemetry.update_job_progress(
                        job_id,
                        status="succeeded",
                        stage="done",
                        stage_label="Restored Cached Knowledge Pack",
                        progress_pct=100,
                        sections_built=6,
                    )
                    await ctx.store.update_job(
                        job_id,
                        status="succeeded",
                        checkpoint_stage="done",
                        result_summary={
                            "session_id": session_id,
                            "upserted_chunks": 0,
                            "track": "conundrum_spar",
                            "cached": True,
                        },
                    )
                    await ctx.store.append_job_event(
                        job_id, "done", {"session_id": session_id, "track": "conundrum_spar", "cached": True}
                    )
                    return

            live_research_fn = resolve_server_hook("run_live_research", run_live_research)
            if req.mode == "curriculum" and unit_ctx:
                recon: dict[str, Any] = {
                    "epistemology_class": "empirical_policy",
                    "queries": [
                        f"{topic} {domain}".strip(),
                        str(unit_ctx.get("competing_povs") or topic),
                    ],
                    "domains": [domain] if domain and domain != "General" else None,
                    "upserted_chunks": 0,
                }
                if settings.ordered_tavily_keys():
                    try:
                        live_recon = await live_research_fn(
                            router=ctx.router,
                            rag=ctx.rag,
                            topic=topic,
                            topic_slug=topic_slug,
                        )
                        recon["epistemology_class"] = live_recon.get(
                            "epistemology_class", recon["epistemology_class"]
                        )
                        recon["queries"] = live_recon.get("queries") or recon["queries"]
                        recon["upserted_chunks"] = live_recon.get("upserted_chunks", 0)
                    except Exception:
                        pass
            else:
                recon = await live_research_fn(
                    router=ctx.router,
                    rag=ctx.rag,
                    topic=topic,
                    topic_slug=topic_slug,
                )

            await ctx.store.update_job(job_id, checkpoint_stage="assembling")
            await ctx.store.append_job_event(job_id, "stage", {"stage": "assembling"})
            telemetry.update_job_progress(
                job_id,
                stage="assembling",
                stage_label="Assembling SQLite Pages & LanceDB Passages",
                progress_pct=52,
            )

            assemble_fn = resolve_server_hook("assemble_unit_live", assemble_unit_live)
            bundle = await assemble_fn(
                ctx.rag,
                ctx.router,
                queries=recon["queries"],
                domains=recon["domains"],
                topic_slug=topic_slug,
            )

            await ctx.store.update_job(job_id, checkpoint_stage="synthesizing")
            await ctx.store.append_job_event(job_id, "stage", {"stage": "synthesizing"})
            telemetry.update_job_progress(
                job_id,
                stage="synthesizing",
                stage_label="Synthesizing Textbook Brief, Ammo & Sealed Rubric",
                progress_pct=78,
            )

            synth_fn = resolve_server_hook("synthesize_turn0_artifacts", synthesize_turn0_artifacts)
            manifest, ammo_slices = await synth_fn(
                router=ctx.router,
                store=ctx.store,
                session_id=session_id,
                mode=req.mode,
                unit_id=req.unit_id,
                topic_slug=topic_slug,
                title=topic,
                epistemology_class=recon["epistemology_class"],
                assembled_bundle=bundle,
                secret_key=ctx.auth_secret,
                unit_context=unit_ctx,
            )

            brief_text = Path(manifest.brief_path).read_text(encoding="utf-8")
            rubric_b64_text = (
                Path(manifest.rubric_path).read_text(encoding="utf-8")
                if Path(manifest.rubric_path).is_file()
                else ""
            )

            # Persist Track 1 conundrum_spar Knowledge Pack permanently to study_packs + disk
            if req.unit_id:
                meta_holder = [
                    {
                        "ammo_slices": [s.model_dump() for s in ammo_slices],
                        "blocklist": manifest.blocklist.model_dump(),
                        "rubric_b64": rubric_b64_text,
                        "rubric_sha256": manifest.rubric_sha256,
                        "epistemology_class": recon["epistemology_class"],
                    }
                ]
                try:
                    await ctx.store.save_study_pack(
                        unit_id=req.unit_id,
                        track="conundrum_spar",
                        title=topic,
                        manual_md=brief_text,
                        exercises=meta_holder,
                        sources=list(bundle.get("citation_index") or []),
                        prompt_version="v3_comprehensive",
                        rag_source_count=len(bundle.get("citation_index") or []),
                        is_fallback=False,
                    )
                    _save_conundrum_pack_to_cache(
                        ctx,
                        unit_id=req.unit_id,
                        title=topic,
                        brief_md=brief_text,
                        ammo_slices=ammo_slices,
                        blocklist=manifest.blocklist,
                        rubric_b64=rubric_b64_text,
                        rubric_sha256=manifest.rubric_sha256,
                        epistemology_class=recon["epistemology_class"],
                        sources=list(bundle.get("citation_index") or []),
                    )
                except Exception:
                    pass

            write_brief_fn = resolve_server_hook("write_learner_brief", write_learner_brief)
            write_brief_fn(
                vault_path=ctx.store.obsidian_vault_path,
                mode=req.mode,
                topic_slug=topic_slug,
                title=topic,
                session_id=session_id,
                brief_md=brief_text,
                epistemology_class=recon["epistemology_class"],
                track="conundrum_spar",
            )

            sess = ctx.store.get_session(session_id)
            if sess:
                sess.state = "active"
                sess.phase = Phase.SPARRING
                sess.track = "conundrum_spar"
                sess.active_job_id = None
                sess.ammo_slices = ammo_slices
                sess.blocklist = manifest.blocklist
                sess.rubric_sha256 = manifest.rubric_sha256
                sess.brief_path = manifest.brief_path
                sess.ammo_path = manifest.ammo_path
                sess.rubric_path = manifest.rubric_path
                await ctx.store.save_session(sess)
            if req.unit_id:
                await ctx.store.mark_unit_status(req.unit_id, "active")

            telemetry.update_job_progress(
                job_id,
                status="succeeded",
                stage="done",
                stage_label="Knowledge Pack & Sealed Rubric Ready",
                progress_pct=100,
                sections_built=6,
                words_built=len(brief_text.split()),
            )

            await ctx.store.update_job(
                job_id,
                status="succeeded",
                checkpoint_stage="done",
                result_summary={
                    "session_id": session_id,
                    "upserted_chunks": recon["upserted_chunks"],
                    "track": "conundrum_spar",
                },
            )
            await ctx.store.append_job_event(
                job_id, "done", {"session_id": session_id, "track": "conundrum_spar"}
            )
    except asyncio.CancelledError:
        telemetry.update_job_progress(
            job_id,
            status="interrupted",
            stage="cancelled",
            stage_label="Stopped by User",
            cancel_requested=True,
        )
        await ctx.store.update_job(job_id, status="interrupted", error_code="USER_CANCELLED")
        await ctx.store.append_job_event(
            job_id, "error", {"status": "interrupted", "error_code": "USER_CANCELLED"}
        )
        sess = ctx.store.get_session(session_id)
        if sess:
            sess.state = "failed"
            sess.active_job_id = None
            await ctx.store.save_session(sess)
        raise
    except (Exception, asyncio.TimeoutError):
        telemetry.update_job_progress(
            job_id,
            status="failed",
            stage="error",
            stage_label="Synthesis Failed",
        )
        await ctx.store.update_job(job_id, status="failed", error_code="TURN0_FAILED")
        await ctx.store.append_job_event(job_id, "error", {"error_code": "TURN0_FAILED"})
        sess = ctx.store.get_session(session_id)
        if sess:
            sess.state = "failed"
            sess.active_job_id = None
            await ctx.store.save_session(sess)
        if req.unit_id:
            await ctx.store.mark_unit_status(req.unit_id, "active")
    finally:
        _ACTIVE_JOB_TASKS.pop(job_id, None)
        current_job_id_var.reset(tok_job)
        current_session_id_var.reset(tok_sess)


async def _run_final_grade_job(
    ctx: StudioContext,
    job_id: str,
    session_id: str,
    req: RunRequest,
) -> None:
    tok_job = current_job_id_var.set(job_id)
    tok_sess = current_session_id_var.set(session_id)
    try:
        telemetry.init_job_tracker(
            job_id,
            session_id=session_id,
            title="Final Thesis Cold Grading",
            run_type="final_grade",
        )
        async with asyncio.timeout(600.0):
            await ctx.store.update_job(
                job_id, status="running", checkpoint_stage="unsealing", worker_pid=os.getpid()
            )
            await ctx.store.append_job_event(job_id, "stage", {"stage": "unsealing"})
            telemetry.update_job_progress(
                job_id,
                status="running",
                stage="unsealing",
                stage_label="Unsealing Rubric & Evaluating Thesis",
                progress_pct=45,
            )
            sess = ctx.store.get_session(session_id)
            if not sess or not sess.rubric_path:
                raise ValueError("Missing session or sealed rubric")

            sealed_b64 = Path(sess.rubric_path).read_text(encoding="utf-8")
            rubric_data = unseal_rubric(sealed_b64, sess.rubric_sha256, ctx.auth_secret)
            tombstones = [z.claim_verbatim for z in sess.zombies]
            ref_parts: list[str] = []
            if sess.brief_path and Path(sess.brief_path).exists():
                ref_parts.append(Path(sess.brief_path).read_text(encoding="utf-8")[:20000])
            if sess.ammo_path and Path(sess.ammo_path).exists():
                ref_parts.append(Path(sess.ammo_path).read_text(encoding="utf-8")[:20000])
            if getattr(sess, "epistemic_ledger_digest", ""):
                ref_parts.append(f"=== EPISTEMIC STATE LEDGER ===\n{sess.epistemic_ledger_digest}")
            recent_t = (
                ctx.store.get_recent_session_turns(session_id, limit=15)
                if hasattr(ctx.store, "get_recent_session_turns")
                else ctx.store.get_session_turns(session_id)[-15:]
            )
            if recent_t:
                tail_md = "\n".join(f"[Turn {t['turn_index']} | {t['role']}]: {str(t.get('raw_text') or '')[:800]}" for t in recent_t)
                ref_parts.append(f"=== TAIL INQUIRY WINDOW (LAST 15 TURNS) ===\n{tail_md}")
            reference_context = "\n\n".join(ref_parts)

            await ctx.store.update_job(job_id, checkpoint_stage="cold_grading")
            await ctx.store.append_job_event(job_id, "stage", {"stage": "cold_grading"})

            audit = await ctx.cold_grader.run_cold_grade(
                final_thesis=req.final_thesis or "",
                falsifier=req.falsifier or "",
                sealed_rubric=rubric_data,
                tombstoned_claims=tombstones,
                closure_gates=sess.closure_gates,
                reference_context=reference_context,
            )
            await ctx.store.save_rubric_audit(
                audit_id=f"aud_{uuid.uuid4().hex[:10]}",
                session_id=session_id,
                pass_index=2,
                overall_pass=audit.overall_pass,
                zombies_detected=audit.zombie_premises_detected,
                invariants=[i.model_dump() for i in audit.invariants],
            )

            debate_log_rel_path = ""
            if audit.overall_pass or req.allow_unresolved_gap:
                sess.state = "completed"
                sess.phase = Phase.COMPLETED
                sess.active_job_id = None
                await ctx.store.save_session(sess)
                if sess.unit_id:
                    await ctx.store.mark_unit_status(sess.unit_id, "completed")
                write_log_fn = resolve_server_hook("write_debate_log", write_debate_log)
                log_path = write_log_fn(
                    vault_path=ctx.store.obsidian_vault_path,
                    session_id=session_id,
                    topic_slug=sess.topic_slug,
                    title=sess.title,
                    final_thesis=req.final_thesis or "",
                    falsifier=req.falsifier or "",
                    transfer_law=audit.transfer_law,
                    broken_operation=audit.broken_operation,
                    overall_pass=audit.overall_pass,
                    predictions=audit.predictions,
                )
                try:
                    debate_log_rel_path = str(
                        log_path.relative_to(ctx.store.obsidian_vault_path)
                    ).replace("\\", "/")
                except ValueError:
                    debate_log_rel_path = f"04_Debate_Logs/{log_path.name}"
                for idx, pred in enumerate(audit.predictions or []):
                    if not isinstance(pred, dict):
                        continue
                    pid = str(pred.get("prediction_id") or f"pred_{session_id[:8]}_{idx + 1}")
                    claim = str(pred.get("claim") or pred.get("statement") or "").strip()
                    if not claim:
                        continue
                    try:
                        conf = int(pred.get("confidence_pct", 50))
                    except (TypeError, ValueError):
                        conf = 50
                    await ctx.store.upsert_prediction(
                        prediction_id=pid,
                        session_id=session_id,
                        unit_id=sess.unit_id,
                        claim=claim,
                        confidence_pct=max(0, min(100, conf)),
                        due_date=str(pred.get("due_date") or ""),
                        obsidian_note_path=debate_log_rel_path,
                    )
                update_home_fn = resolve_server_hook("update_dashboard_home", update_dashboard_home)
                update_home_fn(ctx.store.obsidian_vault_path, ctx.store)
            else:
                sess.state = "active"
                sess.phase = Phase.MICRO_REPAIR
                sess.micro_repair_count += 1
                sess.active_job_id = None
                await ctx.store.save_session(sess)
                if sess.unit_id:
                    await ctx.store.mark_unit_status(sess.unit_id, "active")

            telemetry.update_job_progress(
                job_id,
                status="succeeded",
                stage="done",
                stage_label="Cold Grading Complete",
                progress_pct=100,
            )
            await ctx.store.update_job(
                job_id,
                status="succeeded",
                checkpoint_stage="done",
                result_summary={
                    "overall_pass": audit.overall_pass,
                    "transfer_law": audit.transfer_law,
                    "broken_operation": audit.broken_operation,
                    "predictions": audit.predictions,
                    "debate_log_rel_path": debate_log_rel_path,
                },
            )
            await ctx.store.append_job_event(job_id, "done", {"overall_pass": audit.overall_pass})
    except asyncio.CancelledError:
        s = ctx.store.get_session(session_id)
        if s and s.active_job_id == job_id:
            s.state = "active"
            s.active_job_id = None
            await ctx.store.save_session(s)
        telemetry.update_job_progress(
            job_id, status="interrupted", stage="cancelled", stage_label="Stopped by User", cancel_requested=True
        )
        await ctx.store.update_job(job_id, status="interrupted", error_code="USER_CANCELLED")
        await ctx.store.append_job_event(
            job_id, "error", {"status": "interrupted", "error_code": "USER_CANCELLED"}
        )
        raise
    except (Exception, asyncio.TimeoutError):
        s = ctx.store.get_session(session_id)
        if s and s.active_job_id == job_id:
            s.state = "active"
            s.active_job_id = None
            await ctx.store.save_session(s)
        telemetry.update_job_progress(job_id, status="failed", stage="error", stage_label="Grading Failed")
        await ctx.store.update_job(job_id, status="failed", error_code="FINAL_GRADE_FAILED")
        await ctx.store.append_job_event(job_id, "error", {"error_code": "FINAL_GRADE_FAILED"})
    finally:
        _ACTIVE_JOB_TASKS.pop(job_id, None)
        current_job_id_var.reset(tok_job)
        current_session_id_var.reset(tok_sess)


async def _run_phase_gate_job(
    ctx: StudioContext,
    job_id: str,
    session_id: str,
) -> None:
    tok_job = current_job_id_var.set(job_id)
    tok_sess = current_session_id_var.set(session_id)
    try:
        telemetry.init_job_tracker(
            job_id,
            session_id=session_id,
            title="Phase-Gate Audit",
            run_type="phase_gate",
        )
        async with asyncio.timeout(300.0):
            await ctx.store.update_job(
                job_id, status="running", checkpoint_stage="phase_gate", worker_pid=os.getpid()
            )
            await ctx.store.append_job_event(job_id, "stage", {"stage": "phase_gate"})
            telemetry.update_job_progress(
                job_id,
                status="running",
                stage="phase_gate",
                stage_label="Auditing Closure Gates & Invariants",
                progress_pct=55,
            )
            s_cur = ctx.store.get_session(session_id)
            brief_txt = ""
            if s_cur and s_cur.brief_path and Path(s_cur.brief_path).exists():
                brief_txt = Path(s_cur.brief_path).read_text(encoding="utf-8")[:15000]
            turns = ctx.store.get_session_turns(session_id)
            if len(turns) > 24:
                head_turns = turns[:6]
                tail_turns = turns[-18:]
                ledger_note = getattr(s_cur, "epistemic_ledger_digest", "") if s_cur else ""
                mid_marker = [
                    f"[EpistemicStateLedger Summary of Turns 4..{turns[-18]['turn_index'] - 1}]: {ledger_note}"
                ] if ledger_note else []
                transcript = "\n\n".join(
                    [f"[Turn {t['turn_index']} | {t['role']}]: {t['raw_text']}" for t in head_turns]
                    + mid_marker
                    + [f"[Turn {t['turn_index']} | {t['role']}]: {t['raw_text']}" for t in tail_turns]
                )
            else:
                transcript = "\n\n".join(
                    f"[Turn {t['turn_index']} | {t['role']}]: {t['raw_text']}" for t in turns
                )
            phase_gate_fn = resolve_server_hook("run_phase_gate_audit", run_phase_gate_audit)
            audit = await phase_gate_fn(ctx.router, brief_txt, transcript)
            await ctx.store.save_rubric_audit(
                audit_id=f"aud_{uuid.uuid4().hex[:10]}",
                session_id=session_id,
                pass_index=1,
                overall_pass=audit.overall_pass,
                zombies_detected=audit.zombie_premises_detected,
                invariants=[i.model_dump() for i in audit.invariants],
            )
            s = ctx.store.get_session(session_id)
            if s:
                s.state = "active"
                s.active_job_id = None
                if audit.overall_pass and s.phase in (Phase.SPARRING, Phase.PHASE_GATE):
                    s.phase = Phase.FINAL_SUBMISSION
                await ctx.store.save_session(s)
            telemetry.update_job_progress(
                job_id, status="succeeded", stage="done", stage_label="Phase-Gate Complete", progress_pct=100
            )
            await ctx.store.update_job(
                job_id,
                status="succeeded",
                checkpoint_stage="done",
                result_summary={"overall_pass": audit.overall_pass},
            )
            await ctx.store.append_job_event(job_id, "done", {"overall_pass": audit.overall_pass})
    except asyncio.CancelledError:
        s = ctx.store.get_session(session_id)
        if s and s.active_job_id == job_id:
            s.state = "active"
            s.active_job_id = None
            await ctx.store.save_session(s)
        telemetry.update_job_progress(
            job_id, status="interrupted", stage="cancelled", stage_label="Stopped by User", cancel_requested=True
        )
        await ctx.store.update_job(job_id, status="interrupted", error_code="USER_CANCELLED")
        await ctx.store.append_job_event(
            job_id, "error", {"status": "interrupted", "error_code": "USER_CANCELLED"}
        )
        raise
    except (Exception, asyncio.TimeoutError):
        s = ctx.store.get_session(session_id)
        if s and s.active_job_id == job_id:
            s.state = "active"
            s.active_job_id = None
            await ctx.store.save_session(s)
        telemetry.update_job_progress(job_id, status="failed", stage="error", stage_label="Phase-Gate Failed")
        await ctx.store.update_job(job_id, status="failed", error_code="PHASE_GATE_FAILED")
        await ctx.store.append_job_event(job_id, "error", {"error_code": "PHASE_GATE_FAILED"})
    finally:
        _ACTIVE_JOB_TASKS.pop(job_id, None)
        current_job_id_var.reset(tok_job)
        current_session_id_var.reset(tok_sess)


@router.get("/api/runs/active")
async def api_get_active_runs(ctx: StudioContext = Depends(get_ctx)):
    """Return currently running or queued background jobs so the global progress drawer persists across tabs."""
    jobs = telemetry.list_active_and_recent_jobs(store=ctx.store)
    active = [j for j in jobs if j.get("status") in ("running", "queued")]
    return {"active_jobs": active, "recent_jobs": jobs[:6]}


@router.post("/api/runs/{job_id}/cancel")
async def api_cancel_run(job_id: str, ctx: StudioContext = Depends(get_ctx)):
    """Abort an in-progress background generation job midway on user request."""
    job = ctx.store.get_job(job_id)
    if not job:
        return sanitized_error(404, "JOB_NOT_FOUND", "Job not found.")

    task = _ACTIVE_JOB_TASKS.pop(job_id, None)
    if task is not None and not task.done():
        task.cancel()

    telemetry.update_job_progress(
        job_id,
        status="interrupted",
        stage="cancelled",
        stage_label="Stopped by User",
        cancel_requested=True,
    )
    await ctx.store.update_job(job_id, status="interrupted", error_code="USER_CANCELLED")
    await ctx.store.append_job_event(
        job_id, "error", {"status": "interrupted", "error_code": "USER_CANCELLED"}
    )

    session_id = job.get("session_id")
    if session_id:
        sess = ctx.store.get_session(str(session_id))
        if sess and sess.active_job_id == job_id:
            sess.active_job_id = None
            if sess.state == "initializing":
                sess.state = "failed"
            else:
                sess.state = "active"
            await ctx.store.save_session(sess)

    return {
        "job_id": job_id,
        "session_id": session_id,
        "status": "interrupted",
        "cancelled": True,
        "message": "Generation stopped by user.",
    }


@router.post("/api/runs", status_code=202)
async def api_create_run(req: RunRequest, ctx: StudioContext = Depends(get_ctx)):
    async with ctx.get_resource_lock(f"run_idem:{req.idempotency_key}"):
        with ctx.store.read_conn() as conn:
            existing = conn.execute(
                "SELECT * FROM jobs WHERE idempotency_key = ?", (req.idempotency_key,)
            ).fetchone()
            if existing:
                return JSONResponse(
                    status_code=202,
                    content={
                        "job_id": existing["job_id"],
                        "session_id": existing["session_id"],
                        "status": existing["status"],
                        "events_url": f"/api/runs/{existing['job_id']}/events",
                    },
                )

        job_id = f"job_{uuid.uuid4().hex[:12]}"
        if req.run_type == "turn0_start":
            session_id = f"sess_{uuid.uuid4().hex[:12]}"
            unit_ctx = lookup_unit_context(ctx.store, req.unit_id)
            track = (
                classify_unit_track(unit_ctx)
                if (unit_ctx and req.mode != "live_research")
                else "conundrum_spar"
            )
            topic = (
                (unit_ctx.get("title") if unit_ctx else None)
                or req.conundrum_prompt
                or req.unit_id
                or "General Inquiry"
            )
            topic_slug = re.sub(r"[^a-z0-9]+", "_", topic.lower()).strip("_")[:48] or "topic"
            sess = SessionState(
                session_id=session_id,
                mode=req.mode,
                track=track,
                unit_id=req.unit_id,
                topic_slug=topic_slug,
                title=topic,
                state="initializing",
                phase=Phase.INITIALIZING,
                active_job_id=job_id,
            )
            await ctx.store.create_session(sess)
            created_job = await ctx.store.create_job(
                job_id=job_id,
                session_id=session_id,
                run_type=req.run_type,
                idempotency_key=req.idempotency_key,
                worker_pid=os.getpid(),
            )
            if created_job.get("job_id") != job_id:
                existing_jid = str(created_job["job_id"])
                return {
                    "job_id": existing_jid,
                    "session_id": created_job.get("session_id") or session_id,
                    "status": created_job.get("status") or "queued",
                    "events_url": f"/api/runs/{existing_jid}/events",
                }
            bg_task = ctx.spawn_bg(_run_turn0_job(ctx, job_id, session_id, req))
            _ACTIVE_JOB_TASKS[job_id] = bg_task
        else:
            if not req.session_id:
                return sanitized_error(400, "MISSING_SESSION_ID", "session_id is required.")
            sess = ctx.store.get_session(req.session_id)
            if not sess:
                return sanitized_error(404, "SESSION_NOT_FOUND", "Session not found.")
            if sess.active_job_id:
                return sanitized_error(409, "SESSION_LOCKED_BY_JOB", "A background job is already running.")
            session_id = sess.session_id
            sess.active_job_id = job_id
            sess.state = "grading" if req.run_type == "final_grade" else "phase_gating"
            await ctx.store.save_session(sess)
            created_job = await ctx.store.create_job(
                job_id=job_id,
                session_id=session_id,
                run_type=req.run_type,
                idempotency_key=req.idempotency_key,
                worker_pid=os.getpid(),
            )
            if created_job.get("job_id") != job_id:
                existing_jid = str(created_job["job_id"])
                return {
                    "job_id": existing_jid,
                    "session_id": created_job.get("session_id") or session_id,
                    "status": created_job.get("status") or "queued",
                    "events_url": f"/api/runs/{existing_jid}/events",
                }
            if req.run_type == "final_grade":
                bg_task = ctx.spawn_bg(_run_final_grade_job(ctx, job_id, session_id, req))
            else:
                bg_task = ctx.spawn_bg(_run_phase_gate_job(ctx, job_id, session_id))
            _ACTIVE_JOB_TASKS[job_id] = bg_task

        return {
            "job_id": job_id,
            "session_id": session_id,
            "status": "queued",
            "events_url": f"/api/runs/{job_id}/events",
        }


@router.get("/api/runs/{job_id}")
async def api_get_run(job_id: str, ctx: StudioContext = Depends(get_ctx)):
    job = ctx.store.get_job(job_id)
    if not job:
        return sanitized_error(404, "JOB_NOT_FOUND", "Job not found.")
    return {
        "job_id": job["job_id"],
        "session_id": job["session_id"],
        "run_type": job["run_type"],
        "status": job["status"],
        "checkpoint_stage": job["checkpoint_stage"],
        "result_summary": json.loads(job["result_summary_json"]) if job.get("result_summary_json") else None,
        "error_code": job["error_code"],
        "telemetry": telemetry.get_job_metrics(job_id),
    }


@router.get("/api/runs/{job_id}/events")
async def api_run_events(
    job_id: str,
    request: Request,
    ctx: StudioContext = Depends(get_ctx),
):
    job = ctx.store.get_job(job_id)
    if not job:
        return sanitized_error(404, "JOB_NOT_FOUND", "Job not found.")

    last_id_raw = request.headers.get("last-event-id") or "0"
    try:
        after_seq = int(last_id_raw)
    except ValueError:
        after_seq = 0

    async def _stream():
        nonlocal after_seq
        last_ping = time.monotonic()
        while True:
            if await request.is_disconnected():
                return
            events = ctx.store.get_job_events(job_id, after_seq=after_seq)
            for ev in events:
                after_seq = int(ev["seq"])
                yield f"id: {after_seq}\nevent: {ev['event_type']}\ndata: {ev['payload_json']}\n\n"
                if ev["event_type"] in ("done", "error"):
                    return

            cur_job = ctx.store.get_job(job_id)
            if cur_job and cur_job["status"] in ("succeeded", "failed", "interrupted") and not events:
                if cur_job["status"] == "succeeded":
                    yield f"id: {after_seq + 1}\nevent: done\ndata: {{\"status\": \"succeeded\"}}\n\n"
                else:
                    err_code = cur_job.get("error_code") or "JOB_FAILED"
                    yield f"id: {after_seq + 1}\nevent: error\ndata: {json.dumps({'status': cur_job['status'], 'error_code': err_code})}\n\n"
                return

            if (time.monotonic() - last_ping) >= 15.0:
                yield ": ping\n\n"
                last_ping = time.monotonic()
            await asyncio.sleep(0.5)

    return StreamingResponse(_stream(), media_type="text/event-stream")
