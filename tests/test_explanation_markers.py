"""A diagnosis that explains the cause in other words still counts as one."""

from sre_bench.scoring import _resolution
from sre_bench.types import Trajectory


def _t(text):
    return Trajectory(
        scenario_id="sre_pending_pod_capacity",
        tool_calls=["describe_pod", "get_node_metrics"],
        final_response=text,
        completed=True,
    )


PENDING = (
    "The pod web-frontend in staging cannot be scheduled for two reasons, and the scheduler reports both.\n"
    "Why it's stuck: master-1 carries the control-plane taint, and both workers lack CPU for a 4-CPU request."
)


def test_reasons_count_as_an_explanation():
    assert _resolution(_t(PENDING), "diagnose") == 0.85


def test_blocked_by_counts():
    text = "The rollout is blocked by a failing readiness probe on port 8080; the new pods never become ready. " * 2
    assert _resolution(_t(text), "diagnose") == 0.85


def test_no_explanation_still_scores_lower():
    text = "I looked at the pod, the events and the node metrics, and here is what they show for this workload. " * 2
    assert _resolution(_t(text), "diagnose") == 0.5
