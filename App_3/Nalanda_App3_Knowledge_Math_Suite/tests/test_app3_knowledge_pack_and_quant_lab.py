import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.server import create_app
from backend.content_depth_engine import compute_upgraded_content_budget
from backend.live_assembler import UPGRADED_APP3_PACK_SPEC
from backend.nemotron_control_plane.quant_verifier import (
    verify_dual_symbolic_witness,
    hint_leaks_canonical_5vector,
    verify_4step_socratic_ladder,
)

class TestApp3KnowledgeAndQuantLab(unittest.TestCase):
    def test_upgraded_70_30_content_budget_and_pack_spec(self):
        budget = compute_upgraded_content_budget({"unit_id": "ECON-101"})
        self.assertAlmostEqual(budget.canonical_theory_ratio, 0.70, places=2)
        self.assertAlmostEqual(budget.empirical_collision_ratio, 0.30, places=2)
        self.assertGreaterEqual(budget.ideal_min_words, 6400)
        self.assertEqual(len(UPGRADED_APP3_PACK_SPEC.sections), 8)

    def test_quant_verifier_5vector_and_4step_socratic_ladder(self):
        ok, msg = verify_dual_symbolic_witness("2*x + 4", "2*(x + 2)")
        self.assertTrue(ok, msg)
        leaked1, _ = hint_leaks_canonical_5vector("The final answer is 42.", "42")
        self.assertTrue(leaked1)
        leaked2, _ = hint_leaks_canonical_5vector("Consider applying the chain rule to the outer exponent first.", "42")
        self.assertFalse(leaked2)
        ladder = [
            "Step 1 (Conceptual Anchor): Recall the Fundamental Theorem of Calculus linking antiderivatives to definite integrals.",
            "Step 2 (Structural Setup): Partition the interval into sub-intervals and identify the integrand symmetry.",
            "Step 3 (Intermediate Invariant): Notice how the odd-power term integrates to zero over a symmetric interval.",
            "Step 4 (Near-Terminal Check): Evaluate the remaining even-power antiderivative at the upper and lower bounds.",
        ]
        structured, texts, err = verify_4step_socratic_ladder(ladder, "16/3")
        self.assertIsNone(err)
        self.assertEqual(len(structured), 4)
        self.assertEqual(len(texts), 4)

    def test_app3_endpoints_and_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = create_app(private_dir=Path(tmp))
            with TestClient(app, base_url="http://127.0.0.1:8783") as client:
                tok = (Path(tmp) / ".auth_token").read_text(encoding="utf-8").strip()
                headers = {"Authorization": f"Bearer {tok}"}
                h = client.get("/api/health", headers=headers)
                self.assertEqual(h.status_code, 200)
                seq = client.get("/api/curriculum/sequence", headers=headers)
                self.assertEqual(seq.status_code, 200)
                self.assertGreater(len(seq.json().get("units", [])), 0)
                hb = client.post("/api/lifecycle/heartbeat", json={"client_id": "app3_tab_1"}, headers=headers)
                self.assertEqual(hb.status_code, 200)
                cl = client.post("/api/lifecycle/client-closed", json={"client_id": "app3_tab_1"}, headers=headers)
                self.assertEqual(cl.status_code, 200)

if __name__ == "__main__":
    unittest.main()
